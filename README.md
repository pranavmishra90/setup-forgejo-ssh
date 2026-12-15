# setup-forgejo-ssh

Composite action that writes an SSH config and known_hosts, then verifies
host key fingerprints against pinned values.

Built-in hosts: github.com, codeberg.org (ed25519 only).

## Inputs

| Input | Default | Description |
|---|---|---|
| `ssh-host` | `$SSH_FORGEJO_DOMAIN` | Forgejo SSH hostname |
| `ssh-port` | `22` | Forgejo SSH port |
| `use-default-hosts` | `true` | Include built-in github.com and codeberg.org entries |
| `known-hosts-b64` | `''` | Base64 known_hosts entries for your host(s) |
| `expected-fingerprints` | `''` | `ssh-keygen -lf` lines for each entry in `known-hosts-b64` |

## Usage

Pin to a full commit SHA. Tags can move.

```yaml
- uses: your-org/setup-forgejo-ssh@<full-sha> # v1.0.0
  with:
    known-hosts-b64: ${{ vars.SSH_FORGEJO_KNOWN_HOSTS_B64 }}
    expected-fingerprints: |
      256 SHA256:<fp> <your-host> (ED25519)
```

## Customizing

Edit `templates/ssh_config.tmpl` to change SSH options. Edit the `.default`
files to change built-in hosts. Verify any change against the provider's
published fingerprints before merging.
