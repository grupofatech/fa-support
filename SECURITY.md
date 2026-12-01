# F A Support security policy

F A Support is an independent downstream project based on RustDesk and
licensed under AGPL-3.0. It is currently a development source snapshot.
No public binary release has been admitted or signed.

## Reporting vulnerabilities

For vulnerabilities affecting F A Support, use the private vulnerability
reporting feature in the [repository Security tab](https://github.com/grupofatech/fa-support/security).
Do not publish exploit details, credentials, private configuration or
personal data in public issues. Include the affected revision, platform,
impact and a safe reproduction using only systems you are authorized to test.

For upstream RustDesk vulnerabilities, follow the upstream policy in
[docs/SECURITY.md](docs/SECURITY.md). The upstream project is not responsible
for downstream F A Support modifications.

## Release security requirements

- Explicit local approval for remote sessions; visible session controls and termination.
- No bypass of Windows UAC, Defender, SmartScreen or signature verification.
- Verify release artifacts, payload integrity and elevated installation boundaries.
- Validate IPC peer authorization and restricted access controls.
- Verify coexistence with upstream RustDesk and safe installation, removal and rollback.
- Require reviewed, traceable builds, legitimate signatures and timestamp verification
  before general distribution.

These are release requirements, not a declaration that all tests have passed.
No public release is currently supported. Do not deploy development artifacts
as a production release.
