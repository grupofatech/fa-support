# F A Support - development privacy and data-flow inventory

Status: technical inventory, not a final privacy notice or release approval.
Source review at f9a3994698cabd346917f98c94bec1c7ddd64e7e
with hbb_common fae47e024dd83cef6aaecde0aa7d11731df11649.
Scope: Windows client, not an audit of any deployed server or support operation.

| Flow | Source evidence | Release verification required |
| --- | --- | --- |
| Device registration and connection discovery | src/rendezvous_mediator.rs: register_pk sends device ID, UUID, public key and no_register_device flag; register_peer sends ID and serial. The pinned submodule src/config.rs includes rs-ny.rustdesk.com as a default rendezvous server. | Observe actual destinations, fields, timing and retention on the intended configuration. |
| Relay and API selection | src/rendezvous_mediator.rs: get_relay_server; src/common.rs: get_custom_rendezvous_server and get_api_server_. Configurable endpoints and upstream fallback https://admin.rustdesk.com exist. | Confirm actual production routing, providers, transport protections and no unexpected fallback. |
| Remote session data | src/server/video_service.rs, audio_service.rs, clipboard_service.rs and src/clipboard_file.rs contain screen, audio and clipboard/file handling paths. | Verify permission scope, disabled features, visible status, termination and data flow during authorized sessions. |
| Session approval | src/server/connection/fa_local_approval.rs and src/server/connection.rs implement a connection-scoped, one-use approval check. | Test real Windows client and service sessions including denial, disconnect and restart. Unit tests do not prove every end-to-end path. |
| Support contact | flutter/lib/desktop/widgets/fa_support_contact.dart creates an external WhatsApp link containing valid support ID and optional user-entered details. A copy action is also available. | Disclose third-party destination and data in URL; verify explicit interaction and no automatic send. |
| Recording and upload | src/hbbs_http/record_upload.rs contains upstream recording-upload functionality; its enable state defaults to false. | Trace all activation paths, verify production policy, local retention, destination and consent; do not claim the feature cannot be activated without proof. |
| Updates | flutter/lib/desktop/widgets/fa_support_update_policy.dart gates update action on verifiedAvailable; upstream update-check code remains in src/common.rs. | Verify all update entry points and actual network traffic; institutional signature verification must be mandatory. |
| Local configuration and logs | Device identity, settings, keys and diagnostic logging are part of the underlying client. | Inventory exact storage locations, ACLs, secrets handling, retention, removal and identity preservation before release. |

## Required before public distribution

- Capture actual network destinations and data categories in controlled lab sessions.
- Decide which server/operator handles registration, relays and support communications.
- Verify recording/upload, update, account and other inherited features in the actual Windows build.
- Determine purpose, retention, recipients, applicable legal basis and the contact channel for privacy requests with the maintainer and qualified legal review.
- Publish a clear end-user privacy notice reflecting verified behavior, including third-party services, user controls and removal instructions.

This inventory does not claim zero telemetry, zero retention, exclusive institutional
infrastructure, or that remote session content is never stored or transferred.
No customer records, private endpoints, credentials or actual traffic captures
are included here. No public binary is admitted.
