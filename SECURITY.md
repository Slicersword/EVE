# Security and sensitive reports

Do not file public issues containing API keys, runtime tokens, private memories, full owner overlays,
family photographs or raw microphone recordings. Use GitHub private vulnerability reporting if it is
enabled, or contact the repository owner through an established private channel. No dedicated security
contact or response SLA is configured.

## Runtime security

Keep `network.host` at `127.0.0.1` unless trusted-LAN control is required. EVE's local HTTP server
requires the rotating runtime token for command endpoints, but it is not an Internet-facing hardened
service. Do not port-forward it. LAN mode uses plain HTTP; use a trusted network or an SSH tunnel.
The static face/control pages are not a source-code access control boundary. Cloud features are disabled
by default.

## Source-code and repository security

A login form in GitHub Pages HTML/JavaScript cannot protect source files or prevent edits to this
repository. Protect source changes using GitHub account authentication, two-factor authentication,
restricted collaborator access, and protected `main` branch rules. See
[Repository security controls](docs/REPOSITORY_SECURITY.md). The `.github/CODEOWNERS` file requests
maintainer review; GitHub branch rules must require code-owner approval for it to be enforced.

## Secrets and private data

Ignore rules exclude `config/local.json`, `data/`, recordings, credentials and local model downloads.
Before a commit, inspect staged files. If a real secret is committed, revoke/rotate it immediately;
deleting a later copy does not remove it from Git history. Issue attachments and terminal screenshots
need the same review. Never put GitHub credentials, runtime tokens, or private configuration in website
HTML, JavaScript, generated documentation, or other browser-delivered assets.
