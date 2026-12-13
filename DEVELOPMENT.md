# VPSX development record

## 2026-12-13 — single-screen dashboard

Baseline: 69bc4ce8c77f34f74c05aeb60d05319203b4f143 (last successful build 49060499113).

User-approved: no bottom tabs; one power control, configuration manager and diagnostics at upper right, connected-only mode/profile/groups/IP/traffic cards. Retain name, icon, bundle identifier, upstream versions, signing and import fixes. Uses live command client data; unsupported modes disabled; group selection and latency use existing command interfaces. Entry address is configured server (not claimed observed IP); exit IP/region query via ipwho.is on connection and refresh. No hardcoded demo values. Existing log and connection views remain available. WebSocket 10086 repair is separate and not included in this UI revision.

Validation: static source-anchor checks; CI and real device acceptance pending.

Follow-up: retain the upstream external remote-subscription import sheet on the new root and capture only a node tag in the background command closure. Supersedes the initial UI build.

## Unified iOS appearance

Replace repeated custom purple colors with the native AccentColor asset (light: 0.52/0.42/0.68; dark: 0.72/0.64/0.85). Apply tint at the app root so sheets, navigation, configuration editor, settings and controls inherit it. Match explicit UIKit filter-button tints in logs and current connections. Keep system neutral backgrounds, adaptive text contrast, semantic error/warning/connection and log-level colors, and all existing interactions. No core, icon, bundle ID or signing changes. Source anchors checked against the pinned upstream. Compilation and device appearance remain unverified.

## Approved client simplification — stage 1

User approved removal of unused client-side tools, while preserving proxy core support. Replace SFI MainView (delete legacy tab/sidebar/accessory implementations, remote-control root and Taildrop deep link); remove startup Tailscale subscription/peer store/Taildrop managers/imported terminal font bootstrap; delete SFI Ghostty editor wrapper; replace iOS settings and tools with focused network/maintenance screens, remove Tailscale/Ghostty setting section and Hide VPN Icon control. Keep config import, profile editing, log/connection views, network settings, diagnostic reports and upstream license links. No core, bundle ID, icon, signing, home layout or configuration change. Shared terminal/Tailscale/remote-control source and Xcode package dependencies still present pending dependency/build audit (not claimed removed). Shared non-iOS implementations preserved where needed by the upstream project. CI/device validation pending. 10086 WebSocket patch remains separate.
