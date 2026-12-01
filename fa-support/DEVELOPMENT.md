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
