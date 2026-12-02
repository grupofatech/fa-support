# F A Support — Code signing policy (development)

Status: not signed; no public release or signing subscription approved.

F A Support is a downstream AGPL-3.0 project maintained by Grupo F A Tec.
The authoritative source is https://github.com/grupofatech/fa-support.
The upstream project is https://github.com/rustdesk/rustdesk; our current
base is the RustDesk 1.5.3 release commit.

We intend to evaluate legitimate open-source code signing through the
[SignPath Foundation](https://signpath.org/terms.html). No provider,
certificate, entitlement or acceptance is claimed until confirmed.

## Proposed release controls

- The approved source revision, dependency inputs, build scripts and workflow
  must be reviewed and linked to the exact binary hashes.
- Build on a trusted hosted runner. No signing of arbitrary local binaries,
  upstream third-party binaries or unreconciled lab packages.
- Require a manual release approval by an identified authorized maintainer;
  establish author, reviewer and approver membership and verify MFA before
  enabling signing. The actual member list and permissions are pending.
- Check product metadata, payload inventory, licenses, privacy disclosures,
  local consent, installation, removal and rollback before release.
- Verify signatures and timestamps on the final distributed artifacts.
  No automatic release, no security-warning bypass, and no unattended access
  enabled by the signing process.

## Privacy and security

See [SECURITY.md](SECURITY.md). See also the [development data-flow inventory](fa-support/PRIVACY-DATA-FLOWS.md). The downstream privacy policy and complete
network-data inventory must be published and reviewed before general release.
Do not interpret this development policy as a claim of compliance or as a
statement that no information is transmitted.

Report suspected security defects using the repository's private
vulnerability reporting channel. The maintainers must investigate complaints
about signed artifacts and cooperate with the signing provider.

The signing provider statement, named roles and privacy-policy link will be
updated only after approval and verification. The current engineering
packages are deliberately not admitted for installation or distribution.

## Open dependency licensing investigation

See [G5-55C](fa-support/LICENSE-INVESTIGATION.md). License clearance remains blocked pending authoritative evidence and complete notice review.
