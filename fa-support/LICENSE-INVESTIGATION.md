# Dependency licensing investigation — G5-55C

Status: OPEN — release clearance not granted.
Review date: 2026-12-02.
Source baseline: 4682db850812b2749c87b0322c61da5c4f573939.
Upstream RustDesk 1.5.3 base: 95cca3f661f635b3cc85c04935fe8d96d8f432ef.

## Separate upstream repositories

Exact Git revisions and Cargo manifests were inspected locally. The following
snapshots have no explicit Cargo license or license-file declaration and no
repository-root license text in the inspected tree. This is a finding about
available evidence, not a claim that no permission exists elsewhere.

| Component | Pinned source | Status |
| --- | --- | --- |
| hbb_common | [fae47e024dd83cef6aaecde0aa7d11731df11649](https://github.com/rustdesk/hbb_common/tree/fae47e024dd83cef6aaecde0aa7d11731df11649) | Rights-holder clarification required |
| default_net | [78f8f70cd85151a3a2c4a3230d80d5272703c02e](https://github.com/rustdesk-org/default_net/tree/78f8f70cd85151a3a2c4a3230d80d5272703c02e) | Rights-holder clarification required |
| hwcodec | [ec38ebaf2454269d4c5668a57e3813c6e5541be7](https://github.com/rustdesk-org/hwcodec/tree/ec38ebaf2454269d4c5668a57e3813c6e5541be7) | Rights-holder clarification required; externals submodule also needs review |
| impersonate_system | [2f429010a5a10b1fe5eceb553c6672fd53d20167](https://github.com/rustdesk-org/impersonate-system/tree/2f429010a5a10b1fe5eceb553c6672fd53d20167) | Rights-holder clarification required |

Related open upstream requests:
- https://github.com/rustdesk/rustdesk/discussions/15801
- https://github.com/rustdesk-org/hwcodec/issues/10

## Packages within the main upstream tree

The upstream base contains the root LICENCE (GNU AGPL version 3) and the
base, clipboard, remote_printer, virtual_display and dylib_virtual_display
package directories. This establishes repository-level licensing evidence;
it is not a complete per-file rights determination. Do not copy the root
license into unrelated repositories or invent package-level SPDX declarations.

The upstream file libs/clipboard/src/windows/wf_cliprdr.c explicitly contains
an Apache License 2.0 notice and third-party copyright notices. Preserve these
unchanged. Reference license text: https://www.apache.org/licenses/LICENSE-2.0.
Review and include the applicable full license text and attribution with
the corresponding-source and binary distribution materials before release.

## Resolution gates

- [ ] Obtain authoritative statements covering each exact external pin,
  including historical contributions, exclusions and permitted modification
  and redistribution; or qualify a properly licensed alternative.
- [ ] Review repository-level scope, file-level exceptions and third-party
  attribution for the five packages within the main tree.
- [ ] Review all other applicable license expressions, native libraries,
  Flutter, assets, portable wrapper and actual binary contents.
- [ ] Prepare complete corresponding source and required notices.
- [ ] Obtain release/compliance review before any signing or public binary release.

## Upstream inquiry (ready for manual submission)

Hello RustDesk maintainers. We are reviewing the licensing of F A Support,
an AGPL-3.0 downstream RustDesk client, before any binary release.
Could an authorized rights holder clarify the licenses applicable to the four
exact revisions listed above, including historical contributions and any
third-party exclusions? Please identify authoritative license declarations,
required notices and whether modification and source/binary redistribution
are permitted under the applicable terms. We intend to comply with all
corresponding-source obligations. This is a clarification request, not an
allegation of infringement.

Posting attempts on 2026-12-02: the downstream issue endpoint returned 410
(issues disabled); the upstream issue comment endpoint returned 403
(integration lacks access). No upstream inquiry was successfully posted.
This document is the open tracking record. No licenses were changed.
General installation and distribution admission remain false.

## G5-57A - partial attribution follow-up (2026-12-03)

The complete official Apache 2.0 text and a scoped attribution record are
now retained in [third-party/ATTRIBUTION.md](third-party/ATTRIBUTION.md).
The FreeRDP-derived source header is unchanged. Six tracked custom icon fonts
were verified against their upstream blobs; their name tables do not identify
applicable license terms. Fontello identification alone is insufficient.
The four separate upstream repository grants remain unresolved: the public
discussion 15801 remains unanswered and hwcodec issue 10 remains open.
No new posting attempt or permission change was made. No release clearance.