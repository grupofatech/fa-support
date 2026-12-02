# Portable release qualification — G5-56A

Status: OPEN; not admitted for general distribution.

## Dependency evidence correction

Cargo 1.75.0 locate-project --workspace returned the repository root when
invoked in both libs/portable and libs/virtual_display. The root Cargo.lock
records rustdesk-portable-packer 1.5.3. The retained nested portable lockfile
records 0.1.0 and obsolete dependencies; it is historical evidence, not the
workspace build lock. Do not delete or regenerate it as part of this audit.

From the existing locked, Windows-filtered workspace metadata (the union of
features used for the client review), the portable root reaches 30 normal
graph packages (29 explicit license declarations, one first-party-tree root
without a package-level declaration) and six additional build-graph packages
(all with explicit declarations). These are candidate dependencies, not
evidence of actual linkage or a standalone successful build.

The first archive review of the historical nested lockfile (33 entries, 13
archives verified against lock checksums) is retained separately and must
not be represented as current portable licensing coverage.

## Release acceptance contract

The previously homologated VM-only executable and the blocked public
installer remain unchanged. A new portable release must be separately
qualified against exact corresponding-source build inputs and output hashes.

| Gate | Required evidence |
| --- | --- |
| Identity | Institutional version, PE metadata and icon; no laboratory naming |
| Payload | Exact inventory, bounded decoding, SHA-256 and verified entry point |
| Extraction | No writes outside the dedicated extraction root; reject unsafe names and reparse points |
| Failure | Any decoding, verification, write or launch failure is observable; no partial-payload launch |
| Isolation | No deletion of unrelated files, no RustDesk directory collision, safe concurrent launches |
| Consent | Local visible consent and session indicators remain intact; no unattended access enabled |
| Installer | No automatic installation; general installer admission remains blocked until qualified |
| Provenance | Corresponding-source, required notices, inner/outer signature and timestamp verification |

Current source review found a laboratory extraction directory, unchecked
write/decompression errors and mutable cleanup metadata. These are open
qualification findings, not implemented fixes. This document does not
authorize changing runtime behavior or distributing an unsigned wrapper.

## G5-56B — read-only portable tree qualification

The engineering audit now rejects file/directory namespace conflicts,
inconsistent directory spelling, reserved Windows names and missing entry
points before inspecting the payload. verify_portable_tree.py independently
checks a trusted, quiescent existing tree for missing or extra entries,
unexpected types, reparse points, exact sizes and SHA-256 hashes. It is not
a runtime extraction or race-free launch guard and performs no payload writes.

Eleven additional inert-fixture tests passed (67 total). The retained 96-file
lab input tree and its previously embedded blob both passed against the
same manifest (118036431 bytes). The original EXE SHA-256 remains unchanged.
These checks do not qualify the 92-file hosted candidate, actual runtime
extraction, concurrent access, launch failure behavior or signing. All
release gates remain closed.
## G5-56C - isolated native decoder qualification

Source inspection confirmed ignored decompression errors in BinaryData,
ignored directory creation and write errors, and setup returning an entry
point even after these failures. The new payload_integrity.rs module is an
isolated candidate for bounded decompression and legacy checksum validation.
It propagates decode failures, rejects malformed or mismatched checksums and
rejects output exceeding its configured limit (maximum 128 MiB per entry).

Seven Rust unit tests using inert bytes passed with Rust 1.75.0 and five
exact workspace dependency versions/checksums, in a separate offline test
library. No product executable was built or launched. The candidate module
is intentionally not wired into the running wrapper yet. Legacy MD5 checks
are not authentication, and the independent SHA-256 manifest audit remains
required. Runtime error propagation, aggregate bounds, trusted manifest
binding, path and reparse safety, concurrency and cleanup qualification are
still open. No release admission is granted.
## G5-56D - joint read-only evidence gate (partial qualification)

qualify_portable_evidence.py binds the existing blob and tree checks to one
manifest hash. Failures propagate and no success receipt is written before
both checks pass. An existing receipt is not overwritten. Receipt write
errors propagate; interrupted receipt writes are not atomic and a partial
file must not be accepted as evidence. Seven new inert tests passed (74
Python total), 13 monitored source checks passed. Actual retained lab
blob and tree both matched 96 files, 118036431 bytes. Original EXE unchanged.
This is an engineering audit only, not an integrated runtime failure guard,
nor qualification of the hosted candidate. No product binary was built
or executed. General installation and distribution remain blocked.
## G5-56D - atomic evidence publication follow-up

The combined read-only audit now writes a complete JSON receipt to an exclusive
temporary file, flushes and synchronizes it, and publishes it with an exclusive
same-filesystem hard link. Existing receipts are never overwritten. Unsupported
filesystems fail closed. Six new tests passed, including concurrent publication,
simulated synchronization and publication failures, and serialization errors.
The 96-file lab blob/tree audit produced the same receipt as before.
The local evidence directory must be trusted; abrupt process termination may leave
an unpublished .partial file. This does not establish power-loss durability.
No runtime extraction integration or distribution admission is granted.
## G5-56D - independent receipt validation follow-up

verify_portable_receipt.py rejects incomplete JSON, duplicate keys,
nonstandard numbers, extra or missing fields, false success claims,
non-boolean admission flags, mismatched manifest/blob pins and inconsistent
counts. Thirteen new tests passed (93 Python total); 13 source checks
passed. The existing 96-file lab receipt was checked against its manifest
and separately recorded blob hash; the retained blob and original EXE
hashes were rechecked. The receipt validator is a documentary consistency
check, not cryptographic authentication of the issuer, a fresh tree audit,
a runtime launch guard or an authorization mechanism. Runtime
qualification, VM installation and external license grants remain open.