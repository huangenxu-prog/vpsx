from pathlib import Path

root = Path("sing-box-for-apple")

# Remove legacy iOS dashboard card implementations and the remote-control
# screen family from compilation; retain non-iOS upstream sources.
excluded = ["ApplicationLibrary/Views/Abstract/RequestReviewButton.swift","ApplicationLibrary/Views/Dashboard/ActiveDashboardView.swift","ApplicationLibrary/Views/Dashboard/Cards/CardManagementSheet.swift","ApplicationLibrary/Views/Dashboard/Cards/ClashModeCard.swift","ApplicationLibrary/Views/Dashboard/Cards/ConnectionsCard.swift","ApplicationLibrary/Views/Dashboard/Cards/DashboardCard.swift","ApplicationLibrary/Views/Dashboard/Cards/DashboardCardConfiguration.swift","ApplicationLibrary/Views/Dashboard/Cards/DashboardCardHeader.swift","ApplicationLibrary/Views/Dashboard/Cards/DashboardCardLine.swift","ApplicationLibrary/Views/Dashboard/Cards/DashboardCardView.swift","ApplicationLibrary/Views/Dashboard/Cards/DownloadTrafficCard.swift","ApplicationLibrary/Views/Dashboard/Cards/HTTPProxyCard.swift","ApplicationLibrary/Views/Dashboard/Cards/ProfileCard.swift","ApplicationLibrary/Views/Dashboard/Cards/ProfileSelectorButton.swift","ApplicationLibrary/Views/Dashboard/Cards/StatusCard.swift","ApplicationLibrary/Views/Dashboard/Cards/TrafficLineChart.swift","ApplicationLibrary/Views/Dashboard/Cards/UploadTrafficCard.swift","ApplicationLibrary/Views/Dashboard/Components/StartStopButton.swift","ApplicationLibrary/Views/Dashboard/DashboardView.swift","ApplicationLibrary/Views/Dashboard/RemoteDashboardView.swift","ApplicationLibrary/Views/RemoteControl/EditRemoteServerView.swift","ApplicationLibrary/Views/RemoteControl/RemoteControlMenuItems.swift","ApplicationLibrary/Views/RemoteControl/RemoteControlView.swift","ApplicationLibrary/Views/RemoteControl/RemoteUptimeText.swift","ApplicationLibrary/Views/Setting/SponsorsView.swift"]
for relative in excluded:
    path = root / relative
    source = path.read_text()
    path.write_text("#if !os(iOS)\n" + source + "\n#endif\n")


# The new configuration manager was appended to the old picker source.
# Keep the new iOS implementation, exclude only the obsolete picker.
picker = root / "ApplicationLibrary/Views/Dashboard/Cards/ProfilePickerSheet.swift"
source = picker.read_text()
marker = "#if os(iOS)\n@MainActor\npublic struct MinimalSubscriptionsView: View {"
if source.count(marker) != 1:
    raise RuntimeError("Cannot distinguish legacy picker and live configuration manager")
position = source.index(marker)
# Imports must remain available to both platform implementations.
first_decl = source.index("@MainActor\nstruct ProfilePickerSheet: View {")
if first_decl >= position:
    raise RuntimeError("Unexpected configuration source ordering")
source = source[:first_decl] + "#if !os(iOS)\n" + source[first_decl:position] + "\n#endif\n\n" + source[position:]
picker.write_text(source)

# Only the modern Home and its shared traffic card are compiled for iOS.
overview = root / "ApplicationLibrary/Views/Dashboard/Overview/OverviewView.swift"
source = overview.read_text()
start = source.index("@MainActor\npublic struct OverviewView: View {")
end = source.index("#if os(iOS)\nprivate struct MinimalTrafficCard:", start)
source = source[:start] + "#if !os(iOS)\n" + source[start:end] + "#endif\n\n" + source[end:]
overview.write_text(source)

# The SFI root uses concrete views; do not compile the retired generic
# page content router for iOS. The enum remains for import notifications.
navigation = root / "ApplicationLibrary/Views/NavigationPage.swift"
source = navigation.read_text()
start = source.index("    @MainActor\n    var contentView: some View {")
end = source.index("    #if !os(tvOS)\n        @MainActor\n        func visible", start)
source = source[:start] + "    #if !os(iOS)\n" + source[start:end] + "    #endif\n\n" + source[end:]
navigation.write_text(source)

print("VPSX_PRUNE_STAGE3_OK:", len(excluded), "legacy client files excluded from iOS; old Overview and page content router excluded")
