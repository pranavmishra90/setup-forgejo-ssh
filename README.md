# setup-forgejo-ssh

Composite action that writes an SSH config and known_hosts, then verifies
host key fingerprints against pinned values.

Built-in hosts: github.com, codeberg.org (ed25519 only).

## Inputs

| Input | Default | Description |
|---|---|---|
| `ssh-host` | `${{ env.SSH_FORGEJO_DOMAIN }}` | Forgejo SSH hostname |
| `ssh-port` | `22` | Forgejo SSH port |
| `use-default-hosts` | `true` | Include built-in github.com and codeberg.org entries |
| `known-hosts-b64` | `''` | Base64 known_hosts entries for your host(s) |
| `expected-fingerprints` | `''` | `ssh-keygen -lf` lines for each entry in `known-hosts-b64` |

## Usage

Pin to a full commit SHA. Tags can move.

```yaml
env:
  SSH_FORGEJO_DOMAIN: ${{ vars.SSH_FORGEJO_DOMAIN }}

jobs:
  forgejo-remote:
    runs-on: ubuntu-latest
    steps:
      - name: Setup | SSH Config with Known Hosts
        uses: pranavmishra90/setup-forgejo-ssh@main # Recommended to pin an exact SHA
        with:
          known-hosts-b64: ${{ vars.SSH_FORGEJO_KNOWN_HOSTS_B64 }}
          expected-fingerprints: |
            256 SHA256:s82t9cJoC5oqy2aLTG6fSutCsmNZ+2Te/irYu6yX3yk ${{ vars.SSH_FORGEJO_DOMAIN }} (ED25519)
            256 SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU github.com (ED25519)
```

## Customizing

Edit `templates/ssh_config.tmpl` to change SSH options. Edit the `.default`
files to change built-in hosts. Verify any change against the provider's
published fingerprints before merging.
