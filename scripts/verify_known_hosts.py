#!/usr/bin/env python3
"""Verify known_hosts entries against pinned fingerprints, using ssh-keygen."""
import subprocess
import sys
import tempfile
from pathlib import Path


def parse_known_hosts(path: Path) -> list[tuple[str, str, str]]:
    entries = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) < 3:
            sys.exit(f"::error::malformed known_hosts line: {line!r}")
        entries.append((fields[0], fields[1], fields[2]))
    return entries


def parse_expected(path: Path) -> set[tuple[str, str]]:
    """Accepts ssh-keygen -lf output lines, e.g. '256 SHA256:... host (ED25519)'."""
    expected = set()
    for raw in path.read_text().splitlines():
        fields = raw.split()
        if not fields or fields[0].startswith("#"):
            continue
        try:
            i = next(n for n, f in enumerate(fields) if f.startswith("SHA256:"))
            fp, host = fields[i], fields[i + 1]
        except (StopIteration, IndexError):
            sys.exit(f"::error::malformed fingerprint line: {raw!r}")
        expected.add((host, fp))
    return expected


def keygen_fingerprint(index: int, entry: tuple[str, str, str], workdir: Path) -> tuple[str, str]:
    host, ktype, key = entry
    # Public key file format is "type base64 comment". The comment is the host,
    # so ssh-keygen echoes it back in its output.
    path = workdir / f"entry{index}.pub"
    path.write_text(f"{ktype} {key} {host}\n")

    result = subprocess.run(
        ["ssh-keygen", "-lf", str(path), "-E", "sha256"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        sys.exit(f"::error::ssh-keygen failed for {host} ({ktype}): {result.stderr.strip()}")

    # Output: "<bits> SHA256:<fp> <host> (<TYPE>)"
    fields = result.stdout.split()
    return fields[2], fields[1]  # (host, fingerprint)


def main() -> None:
    known_hosts = Path(sys.argv[1])
    expected_file = Path(sys.argv[2])

    entries = parse_known_hosts(known_hosts)

    # Exact duplicate lines collapse here. Different keys of the same type for
    # one host are a real conflict and fail.
    unique: dict[tuple[str, str], str] = {}
    for host, ktype, key in entries:
        prior = unique.setdefault((host, ktype), key)
        if prior != key:
            sys.exit(f"::error::conflicting {ktype} keys for {host}")
    deduped = [(h, t, k) for (h, t), k in unique.items()]

    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        actual = {keygen_fingerprint(i, e, workdir) for i, e in enumerate(deduped)}

    expected = parse_expected(expected_file)

    if actual != expected:
        print("::error::known_hosts fingerprint mismatch")
        print("missing:", sorted(expected - actual))
        print("unexpected:", sorted(actual - expected))
        sys.exit(1)

    print(f"Verified {len(actual)} host key(s).")


if __name__ == "__main__":
    main()
