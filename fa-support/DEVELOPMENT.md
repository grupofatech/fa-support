# F A Support — development source snapshot

This development snapshot is based on RustDesk 1.5.3 commit
95cca3f661f635b3cc85c04935fe8d96d8f432ef, with AGPL-3.0 upstream
licensing and attribution preserved. It is not an official RustDesk release.

The modified Windows client source is included. The laboratory-only installer
handoff has intentionally been removed from this snapshot; general installation
remains disabled in the native code. This is not the corresponding source
for the earlier VM-only installer package and is not a public binary release.

Initialize the pinned hbb_common submodule, then apply the included identity
patch before building. From the root of the checkout:

    git submodule update --init --recursive
    git -C libs/hbb_common apply --check ../../fa-support/patches/hbb-common-app-name.patch
    git -C libs/hbb_common apply ../../fa-support/patches/hbb-common-app-name.patch

Use the existing AGPL licence (LICENCE). The upstream project and its copyright
notices remain intact. F A Support's build/release process, complete packaging
source, third-party inventory, version metadata and privacy/security review
are still being prepared. No signed public artifact or SignPath approval is
claimed. Do not treat upstream workflows or any local test artifact as the
official F A Support release pipeline.

## Windows release identity

The single Windows version/brand source is windows-release.h. The proposed
development version is 0.1.0, independent of the upstream RustDesk 1.5.3
protocol and Cargo/Flutter versions, which remain unchanged. The Flutter PE
resource and portable Rust build script consume this identity. The eventual
MSI ProductVersion and installer assembly version must consume it too.
Keep upstream copyright notices and use the institutional company only for
the derived product metadata; this does not imply Authenticode trust.
No installer is admitted by this metadata change.

## Installer identity generation

From the repository root, run:

    python fa-support/generate_installer_identity.py --output build/installer-identity
    python -m unittest discover -s fa-support -p test_installer_identity.py

Compile the generated AssemblyInfo.generated.cs alongside the installer helper
source, removing duplicate assembly identity attributes from that source.
Read msi-identity.json when authoring the MSI Property table; use its
ProductName, Manufacturer and ProductVersion fields without hard-coded
duplicates. Generated files are build outputs, not separately maintained
version sources. The generator rejects missing, duplicate, inconsistent,
out-of-range or unsafe identity values.

Metadata-only validation on Windows covered a minimal C# executable, a
non-installable MSI database containing only the Property table, and the
previous minimal Flutter resource and Rust portable resource test executables.
This is not a complete installer build, not a signed artifact, and not
distribution admission. General installer source and packaging integration,
security review, dependency inventory and full build remain pending.

### Installer integration evidence

The complete laboratory C# helper source was compiled with generated
assembly metadata, preserving its existing laboratory admission controls.
A separate copy of the laboratory MSI received generated Property values,
a distinct package code and an unconditional installation block. Read-only
checks confirmed the embedded cabinet and icon matched the original.
The resulting metadata gate passed using those two artifacts and the
previous minimal PE resource tests. Neither installer was executed or
distributed; the original artifacts were preserved.

The laboratory helper and MSI are not yet the complete corresponding public
packaging source. General installation remains disabled. Elevated payload
integrity, staging, IPC authorization, rollback and clean-Windows tests
remain release-blocking requirements. See the downstream security policy.
