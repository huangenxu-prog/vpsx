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

## Stage 2 — iOS compile and package pruning

Excluded 28 terminal, Tailscale client management, Taildrop client, Ghostty settings/font and old sidebar Swift implementations from iOS compilation. Removed GhosttyTerminal, GhosttyTheme and libghostty-spm package references from the generated iOS Xcode project; detached Taildrop ShareExtension/ActionExtension from SFI embed and dependency lists, retaining the VPN Extension, FileProviderExtension and existing configuration imports. Removed remote control discovery, callbacks and menu actions from logs while preserving log filtering/export. Other upstream shared remote protocol/storage code and core Tailscale protocol remain; not claimed deleted. Non-iOS source remains but this patched project is intended for SFI archives only, not macOS builds. Static source anchors checked against pinned upstream; compilation and IPA inventory pending. No Go/core, signing, name, icon or home layout changes.

## Stage 3 — legacy UI pruning and IPA acceptance gate

Excluded 26 old dashboard/card, remote-control screen, rating and sponsor Swift files from iOS compilation; old Overview body and generic NavigationPage content router also excluded. MainView uses the existing concrete log, connection, settings and diagnostic views. Existing single-page Home, profile selection, traffic and imported configuration logic retained. Added a real ZIP inventory acceptance gate to CI: records actual IPA bytes, SHA-256, version/build, frameworks, app extensions and per-component size; rejects packaged Ghostty paths and Taildrop share/action extensions, and requires VPN and FileProvider extensions. This checks packaging, not runtime correctness or static-linked binary symbols. Shared command/database/core protocol code intentionally retained to preserve dependencies. No server, core, signing, display name, icon or layout changes. Validation pending CI.

## Stage 3 correction — retain live configuration manager

Review found that ProfilePickerSheet.swift also contains the newly appended MinimalSubscriptionsView. Whole-file iOS exclusion would remove live configuration management. Split at the exact new-view declaration and guard only the legacy picker, retaining imports and new view. Stage 3 now excludes 25 complete implementation files plus the old picker body, Overview body and generic navigation router. This is a concrete source-level regression fix, not a new feature. Existing successful single-home build remains the prior candidate; CI for the corrected pruning build is pending.

## True-device feedback — 10086 startup HTTP 400 and first import

User reproduced rule-set geosite-cn initialization HTTP 400 on device, same symptom as previous geoip-cn case. Pinned 1.15.0-beta.1 WebSocket transport still has the exact URL path/query conflation repaired in the old 1.14.8 builder. Port only that patch and the old local HTTP handshake/request-URI regression tests (adapt upgrade signature to current context argument). CI must reproduce the failure on unpatched core and pass tests after the patch before building. Real subscription result remains unverified. No rule-set URL changes, no server changes. For local import, apply JSON picker results immediately instead of relying on dismissal callback, guard delegate result delivery once, and use exactly one create-completion owner (parent callback or view-model dismiss). BPF confirmation retains the dismissal path. These are plausible lifecycle defects, not a device-confirmed diagnosis of the first-tap symptom. Preserve existing validation, local byte capture and existing home/theme. No old repository writes. Final pre-fix CI 49070016496 completed successfully; this is a new bug-fix candidate, device validation pending.

CI 49072959916 failed before creating a job due to malformed workflow insertion (JavaScript replacement expanded the regex end-anchor followed by a quote). Restored workflow from previous successful revision and inserted the test step literally; verified single upload step and full test command. No further product changes.

## Device feedback — unknown core version and missing beta warning setting

User screenshots show LibboxVersion() = unknown in both About and Core, while the deprecated-feature warning appears on VPN connection. Root cause established from pinned upstream: CoreView displays the existing Disable Deprecated Warnings toggle only when Variant.isBeta is true; Variant.isBeta checks LibboxVersion().contains("-"). The Go builder calls git describe --tags via build_shared.ReadTag and substitutes unknown on failure. Existing workflow fetches only a detached commit. Official upstream tag v1.15.0-beta.1 resolves exactly to pinned f2f39e661e5cdc0afa08e5b5a35a2b8a0b736798 (GitHub tag API verified). Fetch that tag explicitly and require exact tag/commit checks before the existing upstream build. No hardcoded UI version, no altered core runtime, no new settings, no changes to import, signing, icon, bundle IDs or server. User confirmed 10086 connection and JSON/BPF import on device, occasional double import deferred. Expected result: genuine Libbox version 1.15.0-beta.1 and restoration of native warning preference. New CI and device verification pending.
