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

## Source dependency inventory

Run with Python 3.11 or newer, from the repository root:

    python fa-support/inventory_dependencies.py --output build/source-dependencies.json
    python -m unittest discover -s fa-support -p "test_*.py"

An optional --cargo-cache argument points to an existing Cargo registry
source directory for declared license metadata. This does not authenticate
the cache or establish license compatibility. Missing licenses remain null.
The inventory includes three Cargo lockfiles, Flutter's lockfile, vcpkg
declarations and baseline, Python requirements and pinned submodules.
It includes all locked targets, not just the Windows build graph.

At the G5-35 baseline, the source inventory contained 1,159 distinct
Cargo package/version/source entries, 213 Flutter packages and nine
distinct vcpkg dependency names. Local Cargo manifests provided declared
licenses for 973 entries; 186 remained without a declaration in this
inventory. This is not license clearance or a release binary SBOM.
The portable Python brotli requirement is not yet pinned. Native transitive
dependencies, Flutter licenses, redistributables, package contents and
actual Windows build inputs still require reconciliation.

### Packaging source boundary

The public snapshot contains upstream portable packer and MSI authoring
sources. The downstream laboratory MSI was instead built using a separate
table generator, cabinet creation, MSI table import, VM-scoped conditions,
branding and helper compilation. Its corresponding packaging chain is
not yet published in full. Do not use the upstream MSI custom actions as
a substitute for the reviewed downstream installer.

Before admitting a release, parameterize downstream payload, manifest,
identity and output inputs; remove machine-specific build paths from the
public scripts, retain default-deny installation admission, verify
third-party license notices and produce a build-specific SBOM. Never
publish internal laboratory machine identifiers, credentials or unsigned
test artifacts as a release.

SignPath's published terms require an already released project in the
form to be signed, verifiable source builds, manual signing approval,
consistent product metadata, privacy and code signing policies, and MFA.
Its GitHub integration requires GitHub-hosted agents for OSS signing
workflow jobs. No application, certificate or signing approval is claimed.

References: https://signpath.org/terms.html and
https://docs.signpath.io/trusted-build-systems/github .

## Portable blocked MSI fixture

The downstream table-authoring and CAB/database import steps now have a
portable engineering fixture implementation, independent of institutional
machine paths. Run on Windows PowerShell with Python 3.11+ and Windows
Installer/MakeCab available:

    .\fa-support\Build-BlockedMsiFixture.ps1 -Payload <fixture-directory> -Manifest <manifest.json> -Output <new-directory>

The input manifest must contain fixture_only=true, install_admission=false
and a files array with path, size and sha256 entries. Only small UTF-8
text fixtures are accepted. Absolute paths, traversal, reserved Windows
names, reparse points, case-insensitive duplicate paths and content
mismatches are rejected. Output has a separate fixture product identity,
relative cabinet input paths, an unconditional LaunchCondition of 0 and
no install actions, service registration, registry writes or custom actions.

Windows authoring and a read-only database gate passed using two synthetic
text files. The gate checked the exact nine-table set, the sole launch
condition and action, file names and embedded cabinet SHA-256. No MSI
execution or installation was attempted. This is not a production installer,
a complete downstream packaging source, a signed artifact or a release.
Do not repurpose the fixture as a distribution package. Future real
packaging needs separate reviewed implementation and release admission.

## Restricted source CI and payload audit

The inherited upstream workflow definitions are preserved under
fa-support/reference/upstream-workflows, outside GitHub's executable
workflow directory. They are reference material, not an approved
downstream release pipeline. The sole active definition is a manually
dispatched source-test job on a GitHub-hosted Windows runner with read-only
repository permissions, a pinned checkout action and no signing secrets,
release publication, or binary artifacts. This does not build the client.

The laboratory payload audit confirmed all 96 manifest entries and the
embedded portable payload. The Flutter NOTICES.Z archive was decoded as
gzip UTF-8. Presence of notices is not license clearance. The prior
installed executable retains upstream version metadata and the laboratory
helper retains its earlier version. The actual release payload and
corresponding source, third-party notices, binary SBOM and integrated
security gates remain pending.

### GitHub-hosted packaging smoke

The restricted source-check workflow also generates a fresh inert MSI
fixture using the Windows Installer authoring API and MakeCab, and opens
the resulting database read-only. The test checks the exact table set,
unconditional block, only LaunchConditions action, expected fixture file
names and embedded cabinet hash. No installer execution, release upload
or signing occurs. The verifier is specific to the two synthetic test
files, not a general production installer certification.

To reproduce locally on Windows:

    .\fa-support\Test-BlockedMsiFixture.ps1 -Output <new-directory>

The first hosted source-only run (46675299272) passed 17/17 Python tests
at f928a8388df7ab1899ad03ad00aca33e937144f1.

## Windows build input reconciliation

The six generated Rust/Flutter bridge files are included as source in this
snapshot. They match the laboratory generation record (flutter_rust_bridge
1.80.1, Flutter 3.22.3), and the FFI input matches the laboratory source.
The existing desktop build used Flutter 3.24.5 with a small dropdown menu
source correction. Its patch is included under fa-support/patches and
must be applied to that exact SDK revision after verifying the SDK archive.
The patch was reverse-checked against the already patched local SDK.
The stock Flutter engine remains the intended baseline.

windows-build-inputs.json records the previously validated toolchain inputs
and archive digests; it is not a complete provisioner or a new verification
of those remote downloads. windows-source-integrity.json records SHA-256
with LF-normalized line endings for the bridge, its FFI input, the patches
and selected build inputs. Run:

    python fa-support/verify_windows_source_inputs.py

The hosted CI includes this source-integrity gate. This does not establish
that the complete native/Flutter build succeeds on a clean hosted runner.
Native dependency preparation, SDK provisioning, license review, integrated
security tests and complete production packaging are still required.
The second hosted run (46714549955) passed source tests and inert MSI smoke.

### Hosted Windows build preparation

A separate manually dispatched workflow provisions Rust 1.75.0 into a
fresh runner directory, verifies the Flutter 3.24.5 archive and exact
revision, applies the versioned SDK and hbb_common patches, verifies the
LLVM installer digest without executing it, checks out the pinned vcpkg
registry and resolves the native dependency plan with --dry-run. The
rustup and vcpkg executables are hash-checked before use. No binary cache
is used. The workflow remains restricted to the pinned checkout action,
read-only repository permissions and GitHub-hosted Windows. It does not
install native dependencies, build the application, execute the product,
sign or publish artifacts. The full client build remains a separate gate.

### Complete vcpkg registry history

Run 46727150837 verified the Rust, Flutter, LLVM and vcpkg downloads, but
the partial registry clone attempted lazy retrieval of historical port
blobs for amd-amf and ffnvcodec. DNS resolution of github.com failed at
that point. The preparation workflow now uses an unfiltered, non-shallow
registry clone with the same pinned checkout, and validates the Git tree
and each blob of each version override before dependency resolution.
No dependency versions, digest checks or release gates are relaxed.

### Hosted client build (engineering only)

Run 46731174085 approved preparation and the 16-package native resolution
plan. A separate manual Windows workflow now provisions the same inputs
in its own runner, extracts the hash-verified LLVM installer without
running that installer, installs the native dependencies without binary
cache, validates the exact package versions/port revisions and FFmpeg
features, and builds the Rust libraries and Flutter Windows client.
The resulting client manifest is printed to the job log; binaries are
not uploaded, executed, signed or distributed. The existing native
installation admission remains false. The Flutter build uses the same
preview define as the earlier laboratory build. This is an engineering
client build, not the portable wrapper or production MSI. Clean-runner
success, disk capacity, license clearance, packaging and runtime security
are still release-blocking requirements.

### Laboratory license evidence

The read-only collector `collect_windows_license_evidence.py` records native
package and Windows plugin notice locations and SHA-256 digests, associates
plugin DLL names with the locked Flutter package metadata, checks the
stock Flutter engine DLL against the SDK copy, decodes the payload's
NOTICES.Z, and records the FFmpeg build log license declaration. It does
not copy or distribute licenses or binaries, or approve any license.
Use explicit local paths for all inputs and a new JSON output file.
The G5-44 laboratory evidence located notices for 16 native packages and
17 Windows plugins, with 11 packaged plugin DLLs mapped. The local FFmpeg
7.1.1 build declares GPL version 2 or later. Full license compatibility,
corresponding-source obligations, fonts, other components, and actual
clean-runner build evidence must be reviewed before distribution. A local
cache and matching names/versions do not prove provenance or complete
binary-to-source correspondence.

### Native compiler environment correction

Run 46741664875 installed the native dependency plan, passed the native
inventory gate and compiled the virtual display library. The main Rust
library failed when hwcodec selected Visual Studio's bundled vcpkg root
after vcvars64 initialization, rather than the verified isolated root.
The build batch now reasserts the isolated toolchain environment after
vcvars64, uses the absolute pinned Cargo executable, and checks the
required FFmpeg headers and static library before compiling.
Provisioning explicitly installs and checks rustfmt 1.7.0-stable.
A local mock vcvars batch intentionally overwrote the vcpkg root and
triplet; the generated build prefix restored both and passed all four
header/library existence checks. The hosted rebuild remains the
authoritative test of this correction.

### Experimental client cabinet boundary

Run 46748331508 successfully compiled the Windows client from commit
76ae792650081f8c071431eb64eaf1889ff4b110. Its logged manifest lists 92 files
and 82449360 bytes. The exact path inventory is now versioned in
windows-client-paths.json. The laboratory build has one additional decorative
asset, fa_support_desk_art.png, absent from the public source snapshot;
the Flutter widget has an existing drawn fallback. The image remains
outside the public fork pending publication-rights review.

prepare_client_cabinet.py validates the explicit non-admission manifest,
safe paths, size limits and SHA-256, stages only manifest-listed content
under generated flat identifiers, and verifies extraction. The build workflow
now creates and extracts a cabinet in the same runner after client build.
No MSI, executable wrapper, artifact upload, execution or signing is performed.
A local roundtrip of the 92 matching laboratory paths passed; those bytes
are not the hosted build bytes and do not represent its exact source commit.
The clean hosted cabinet roundtrip is a separate pending gate. A complete
installer, source correspondence, licenses and security remain release-blocking.

### Blocked MSI envelope (engineering-only)

The MSI authoring path is deliberately separate from the upstream RustDesk
WiX package. The upstream package contains service creation/removal, firewall
rules, printer installation, process termination, registry and launch actions;
it is not admitted as the F A Support installer without a dedicated review.

Build-BlockedClientMsi.ps1 creates a Windows Installer database containing
the exact manifest-listed client payload in an embedded cabinet. Its schema
is restricted to Property, Directory, Component, Feature, FeatureComponents,
File, Media, LaunchCondition and InstallExecuteSequence. The only execute
sequence action is LaunchConditions and the condition is the constant false
expression 0. No CustomAction, ServiceInstall, ServiceControl, Registry,
Shortcut or InstallFiles action is authored. The package is labelled
BLOCKED / DO NOT INSTALL and is never executed or uploaded.

The local L98 engineering subset test used the 92 manifest paths from the
laboratory build (source baseline 95cca3f661f635b3cc85c04935fe8d96d8f432ef).
The package static verifier confirmed all 92 paths, file sizes, component
mapping, embedded cabinet hash, product metadata and blocked action graph.
This laboratory package does not prove source correspondence to the public
candidate commit. The hosted pipeline must repeat the operation on the
same runner and source commit as its build before that gate can pass.

This is an inert package-structure test only. It is not a deployable installer,
does not authorize installation, and does not satisfy signing, security,
license or distribution admission.

### G5-48 hosted MSI evidence and strengthened package binding

Hosted run 46805403861 succeeded at 0de070a86596cff1eb0b0c0d3ada72abd7baa376:
92 files, blocked MSI 34668544 bytes, SHA256
35abc41293dab2db318c957a37d5d83287e49cfe36d634454f62110d09b1d16c.
The previous run 46802208549 failed cabinet inventory verification; its
exact missing/extra members were not recorded. The newer success does not
explain that earlier failure.

The revised package verifier binds the plan to the original source commit,
path, size, digest and cabinet identifier for every file, checks extraction
of the actual CAB used for MSI authoring, and verifies its embedded stream.
The hosted pipeline now reuses the previously verified CAB rather than
compressing the same payload twice. Missing and unexpected member names
are reported without relaxing the inventory gate. Local revalidation passed
with the 92-file laboratory subset; a new hosted run is still required.

See CODE_SIGNING.md for the development signing policy. No signing
provider or eligibility approval is claimed. Installation and distribution
remain disabled.
### Hosted package verification and native regression gate

Run 46868270472 succeeded at 4c38da735e1ceec91b2faa304793324b86d445ee.
The 92-file cabinet was extracted and verified, and the exact same cabinet
was embedded in the blocked MSI and verified again. CAB SHA-256:
69b38d89e8217053243cf1955d0caf623ef78e29ff9cb77917b5df0fbadf0692.
MSI SHA-256: ac683285da8ba432a41057ef7061e6f58c31afc245d5475cc6734ec1cc544723.
This is still an engineering-only package, not an installable release.

On the elevated L98 test host, a staging fixture had incorrectly modeled
an ordinary owner only at AccessCheck time, although Windows had created
the objects with Administrators as default owner. The test now creates
the verified staged file while impersonating a disposable restricted
token with the user SID as default owner. The product DACL, admission
and production logic are unchanged. Local targeted native tests pass:
7 admission, 3 staging and 5 local session approval. The next hosted
client build also runs these three test groups before packaging. Hosted
execution of these newly integrated regression tests is pending.

### Transactional MSI candidate (G5-50)

The dedicated transactional package is separate from the inert nine-table
fixture. Its 15 tables are derived from the reviewed laboratory MSI
design, the centralized release identity and the exact client manifest.
The x64 per-machine directory is Program Files/FASupport. It has a
dedicated registration marker, fasupport protocol, and a manual-start
FASupport service; there is no StartServices action, shortcut, firewall,
printer or custom-action table. Standard MSI actions are sequenced within
InstallInitialize/InstallFinalize for file/registry/service changes and
removal. Native rollback behavior is not yet proven in a VM.

The literal false LaunchCondition remains mandatory; no build option
enables installation. The registry collision searches are defense in
depth, not a substitute for the protected native handoff and a fresh
elevated preflight. Existing product updates, upgrade/rollback behavior,
local consent, protocol collision and identity preservation must be
validated separately before release. No Upgrade table or update admission
is implemented yet.

The builder copies the verified cabinet, extracts it, checks each file
against the build manifest, authors the MSI, then uses read-only Windows
Installer queries to compare all 15 table contents to the expected contract
and the embedded CAB hash to the verified cabinet. The local engineering
test used the 92-file laboratory subset (not hosted binary correspondence).
A tampered copy with automatic service start was rejected. The next hosted
build repeats the blocked transactional package gate after the existing
inert MSI verification and native regression tests. No executable or MSI is
installed, executed, signed, uploaded or released by this workflow.

### G5-52 hosted transactional candidate evidence

Run 46878249953 succeeded at f9a3994698cabd346917f98c94bec1c7ddd64e7e.
All 15 targeted native regression tests passed (7 admission, 3 staging,
5 local approval), followed by CAB roundtrip and the blocked MSI and
transactional MSI gates. The transactional MSI SHA-256 is
2f721cc43c1e74d1f7291d21bd8627a120971dd2fcf4645be80d1c1a9b5652ea.
The hosted binary was not retained; the local VM denial fixture is a
different engineering artifact. Actual install/uninstall/rollback remain
unqualified. See PRIVACY-DATA-FLOWS.md for the technical privacy review;
actual endpoint and operator policy verification remain release blockers.
### Portable payload audit (G5-53)

The read-only audit_portable_blob.py tool checks the existing trusted local
engineering blob against its explicit non-distribution manifest. It validates
Windows relative paths, uniqueness, inventory and size bounds, entry point,
Brotli decoding, SHA-256 and legacy MD5 fields. It writes only a JSON report,
does not extract files, launch the client or modify the packer. It is an
engineering audit, not a sandbox or parser for arbitrary untrusted archives.
The optional Brotli-dependent tests require the existing pinned Brotli 1.2.0
environment; other Python tests can run without it.

The 96-file previously homologated lab blob passed (118036431 decoded bytes,
SHA-256 fa888871dd83e3e45047869663d791de6e797015a3653ad6f0f527376ddcdcc0).
This does not establish correspondence to the 92-file hosted build.
Review before portable release: the current packer uses a lab-specific
extraction directory; mutable metadata drives cleanup; extraction and
launch failure handling, reparse points, existing-file integrity, resource
overrides, concurrent launches and signature preservation need qualification.
The public packer is not yet release-admitted. No wrapper or installer was
built, executed, signed or distributed in this stage.
