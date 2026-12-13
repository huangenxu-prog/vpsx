from pathlib import Path

root = Path("sing-box-for-apple")
def edit(path, fn):
    p = root / path
    p.write_text(fn(p.read_text()))
def one(s, a, b):
    if s.count(a) != 1:
        raise RuntimeError("Unexpected source anchor: " + a[:120])
    return s.replace(a, b, 1)
def section(s, a, b, replacement):
    i = s.index(a)
    j = s.index(b, i + len(a))
    return s[:i] + replacement + s[j:]

def main(s):
    s=one(s, "    @State private var showGroups = false", "    @State private var showDiagnostics = false\n    @State private var diagnosticPage: NavigationPage = .logs\n    @State private var showGroups = false")
    s=section(s, "    private var tabViewContent: some View {", "    private var sidebarPages:", '''    private var tabViewContent: some View {
        TabView(selection: $selection) {
            ForEach([NavigationPage.dashboard, .groups, .settings], id: \\.self) { page in
                NavigationStackCompat {
                    tabContent(for: page)
                }
                .tag(page)
                .tabItem {
                    switch page {
                    case .dashboard: Label("连接", systemImage: "power")
                    case .groups: Label("策略", systemImage: "square.3.layers.3d")
                    default: Label("订阅", systemImage: "doc.text")
                    }
                }
            }
        }
        .tint(Color.accentColor)
    }

''')
    s=section(s, "    @ViewBuilder\n    private var rootContent: some View {", "    var body: some View {", '''    private var rootContent: some View {
        tabViewContent
    }

''')
    s=section(s, "    @ViewBuilder\n    private func tabContent(for page: NavigationPage, accessoryInset: some View) -> some View {", "    private struct TabAccessoryContainer", '''    @ViewBuilder
    private func tabContent(for page: NavigationPage) -> some View {
        switch page {
        case .dashboard:
            DashboardView()
                .navigationTitle("SingBox")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .topBarTrailing) {
                        Menu {
                            Button { diagnosticPage = .logs; showDiagnostics = true } label: {
                                Label("日志", systemImage: "list.bullet.rectangle")
                            }
                            Button { diagnosticPage = .connections; showDiagnostics = true } label: {
                                Label("连接记录", systemImage: "list.bullet")
                            }
                            Button { diagnosticPage = .settings; showDiagnostics = true } label: {
                                Label("高级设置", systemImage: "gearshape")
                            }
                        } label: {
                            Image(systemName: "ellipsis.circle")
                        }
                    }
                }
        case .groups:
            GroupListView()
                .navigationTitle("策略")
        default:
            MinimalSubscriptionsView()
                .navigationTitle("订阅")
        }
    }

''')
    s=one(s, "    private func sidebarPageContent(for page: NavigationPage, remoteControlInToolbar: Bool) -> some View {", "    @available(iOS 16.0, *)\n    private func sidebarPageContent(for page: NavigationPage, remoteControlInToolbar: Bool) -> some View {")
    s=one(s, "            .sheet(isPresented: $showGroups) {", '''            .sheet(isPresented: $showDiagnostics) {
                NavigationStackCompat {
                    diagnosticPage.contentView
                        .navigationTitle(diagnosticPage == .logs ? "日志" : diagnosticPage.title)
                        .navigationBarTitleDisplayMode(.inline)
                        .toolbar {
                            ToolbarItem(placement: .cancellationAction) {
                                Button("完成") { showDiagnostics = false }
                            }
                        }
                        .onAppear { environments.connect() }
                }
            }
            .sheet(isPresented: $showGroups) {''')
    s=s.replace("selection = .tools", "diagnosticPage = .tools; showDiagnostics = true")
    s=s.replace("selection = .settings", "diagnosticPage = .settings; showDiagnostics = true")
    return s
edit("SFI/MainView.swift", main)

def dashboard(s):
    return one(s, '''                .toolbar {
                    ToolbarItem(placement: .topBarTrailing) {
                        othersMenu
                    }
                }
''', '')
edit("ApplicationLibrary/Views/Dashboard/DashboardView.swift", dashboard)

def power(s):
    s=one(s, "    private let showsRuntimeDuration: Bool", "    private let minimalPower: Bool\n    private let showsRuntimeDuration: Bool")
    s=one(s, "public init(showsRuntimeDuration: Bool = false) {\n        self.showsRuntimeDuration = showsRuntimeDuration", "public init(showsRuntimeDuration: Bool = false, minimalPower: Bool = false) {\n        self.minimalPower = minimalPower\n        self.showsRuntimeDuration = showsRuntimeDuration")
    s=one(s, "ToggleConnectionButton(showsRuntimeDuration: showsRuntimeDuration)", "ToggleConnectionButton(showsRuntimeDuration: showsRuntimeDuration, minimalPower: minimalPower)")
    s=one(s, "        let showsRuntimeDuration: Bool\n", "        let showsRuntimeDuration: Bool\n        let minimalPower: Bool\n")
    s=one(s, "                } label: {\n                    #if os(iOS)", '''                } label: {
                    if minimalPower {
                        Image(systemName: "power")
                            .font(.system(size: 46, weight: .medium))
                            .foregroundStyle(profile.status.isConnectedStrict ? Color.accentColor : Color.secondary)
                            .frame(width: 126, height: 126)
                            .background(Color.accentColor.opacity(0.10), in: Circle())
                            .overlay(Circle().strokeBorder(Color.accentColor.opacity(0.18), lineWidth: 1))
                            .accessibilityLabel(profile.status.isConnected ? "断开连接" : "连接")
                    } else {
                    #if os(iOS)''')
    s=one(s, "                    #endif\n                }\n                .labelStyle(.iconOnly)", "                    #endif\n                    }\n                }\n                .labelStyle(.iconOnly)")
    return s
edit("ApplicationLibrary/Views/Dashboard/Components/StartStopButton.swift", power)

def overview(s):
    s=one(s, "import Foundation\n", "import Foundation\nimport NetworkExtension\n")
    s=one(s, "        WithPerceptionTracking {\n            Group {", """        WithPerceptionTracking {
            #if os(iOS)
            ScrollView {
                VStack(spacing: 24) {
                    VStack(spacing: 18) {
                        StartStopButton(minimalPower: true)
                            .buttonStyle(.plain)
                        HStack(spacing: 8) {
                            Circle()
                                .fill(profile.status == .connected ? Color.green : Color.secondary)
                                .frame(width: 8, height: 8)
                            Text(minimalStatus).font(.title2.weight(.semibold))
                        }
                    }
                    .padding(.top, 38)
                    .padding(.bottom, 10)
                    HStack(spacing: 14) {
                        Image(systemName: "doc.text").font(.title2)
                            .foregroundStyle(Color.accentColor)
                        VStack(alignment: .leading, spacing: 4) {
                            Text("当前配置").font(.caption).foregroundStyle(.secondary)
                            Text(profileList.first { $0.id == selectedProfileID }?.name ?? "未选择配置").font(.headline)
                        }
                        Spacer()
                    }
                    .padding(18)
                    .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))
                    MinimalTrafficCard(client: environments.commandClient, connected: profile.status.isConnectedStrict)
                }
                .padding(20)
            }
            .alert($coordinator.alert)
            #else
            Group {""")
    s=one(s, "            .disabled(!Variant.screenshotMode && (!profile.status.isSwitchable || coordinator.reasserting))\n        }\n    }", """            .disabled(!Variant.screenshotMode && (!profile.status.isSwitchable || coordinator.reasserting))
            #endif
        }
    }

    #if os(iOS)
    private var minimalStatus: String {
        switch profile.status {
        case .connected: return "已连接"
        case .connecting: return "正在连接"
        case .disconnecting: return "正在断开"
        case .reasserting: return "正在重连"
        default: return "未连接"
        }
    }
    #endif""")
    s += '''

#if os(iOS)
private struct MinimalTrafficCard: View {
    let client: CommandClient
    let connected: Bool
    private let accent = Color.accentColor
    var body: some View {
        WithPerceptionTracking {
            VStack(spacing: 16) {
                HStack {
                    if connected, let status = client.status, status.trafficAvailable {
                        metric("arrow.down", "下载", rate: "\\(LibboxFormatBytes(status.downlink))/s")
                        Divider()
                        metric("arrow.up", "上传", rate: "\\(LibboxFormatBytes(status.uplink))/s")
                    } else {
                        metric("arrow.down", "下载", rate: "—")
                        Divider()
                        metric("arrow.up", "上传", rate: "—")
                    }
                }
                .fixedSize(horizontal: false, vertical: true)
                if connected && client.status?.trafficAvailable == true {
                    let samples = client.downlinkHistory
                    let peak = max(samples.max() ?? 0, 1)
                    HStack(alignment: .bottom, spacing: 3) {
                        ForEach(Array(samples.enumerated()), id: \\.offset) { _, value in
                            RoundedRectangle(cornerRadius: 3)
                                .fill(accent.opacity(0.30))
                                .frame(maxWidth: .infinity)
                                .frame(height: max(2, 48 * value / peak))
                        }
                    }
                    .frame(height: 48, alignment: .bottom)
                    .accessibilityLabel("下载流量历史")
                }
            }
            .padding(18)
            .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))
        }
    }

    private func metric(_ symbol: String, _ title: String, rate: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(title, systemImage: symbol).font(.caption).foregroundStyle(accent)
            Text(rate).font(.headline.monospacedDigit()).lineLimit(1).minimumScaleFactor(0.7)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}
#endif
'''
    return s
edit("ApplicationLibrary/Views/Dashboard/Overview/OverviewView.swift", overview)

def groups(s):
    s=one(s, "    @StateModel private var viewModel = GroupListViewModel()", """    @StateModel private var viewModel = GroupListViewModel()
    #if os(iOS)
    @State private var openedGroup: String?
    #endif""")
    s=one(s, "            VStack {\n                if viewModel.isLoading", """            Group {
            #if os(iOS)
                minimalGroups
            #else
            VStack {
                if viewModel.isLoading""")
    s=one(s, "            #if os(iOS)\n            .background", "            #endif\n            }\n            #if os(iOS)\n            .background")
    s=s.rstrip()[:-1]+'''

    #if os(iOS)
    private var minimalGroups: some View {
        ScrollView {
            LazyVStack(spacing: 12) {
                if !environments.commandClient.isConnected {
                    Text("连接后显示策略组").foregroundStyle(.secondary).padding(.top, 40)
                } else if viewModel.groups.isEmpty {
                    Text("暂无策略组").foregroundStyle(.secondary).padding(.top, 40)
                } else {
                    ForEach(viewModel.groups, id: \\.tag) { group in
                        VStack(alignment: .leading, spacing: 12) {
                            Button {
                                withAnimation(.easeInOut(duration: 0.18)) {
                                    openedGroup = openedGroup == group.tag ? nil : group.tag
                                }
                            } label: {
                                HStack(spacing: 14) {
                                    Image(systemName: "square.3.layers.3d").font(.title3)
                                        .foregroundStyle(Color.accentColor)
                                        .frame(width: 36)
                                    VStack(alignment: .leading, spacing: 5) {
                                        Text(group.tag).font(.headline).foregroundStyle(.primary)
                                        HStack(spacing: 6) {
                                            Text(group.selected.isEmpty ? "未选择" : group.selected)
                                            if let item = group.items.first(where: { $0.tag == group.selected }), item.urlTestDelay > 0 {
                                                Text(item.delayString)
                                            }
                                        }.font(.subheadline).foregroundStyle(.secondary).lineLimit(1)
                                    }
                                    Spacer()
                                    Image(systemName: openedGroup == group.tag ? "chevron.up" : "chevron.right")
                                        .font(.subheadline.weight(.semibold)).foregroundStyle(.secondary)
                                }.contentShape(Rectangle())
                            }.buttonStyle(.plain)
                            if openedGroup == group.tag {
                                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 8) {
                                    ForEach(group.items, id: \\.tag) { item in
                                        GroupItemView(groupTag: group.tag, selectable: group.selectable, isSelected: group.selected == item.tag, item: item)
                                    }
                                }
                            }
                        }
                        .padding(16)
                        .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 20))
                    }
                }
            }.padding(16)
        }
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Button {
                    for group in viewModel.groups { viewModel.performGroupURLTest(group.tag) }
                } label: { Image(systemName: "speedometer") }
                .accessibilityLabel("延迟测试")
                .disabled(!environments.commandClient.isConnected || viewModel.groups.isEmpty || !viewModel.testingGroups.isEmpty)
            }
        }
        .onAppear { environments.connect() }
    }
    #endif
}
'''
    return s
edit("ApplicationLibrary/Views/Groups/GroupListView.swift", groups)

def profiles(s):
    s=one(s,"import Library\n","import Library\nimport NetworkExtension\n")
    return s+'''

#if os(iOS)
@MainActor
public struct MinimalSubscriptionsView: View {
    @EnvironmentModel private var environments: ExtensionEnvironments
    @StateModel private var coordinator = DashboardViewModel()
    @StateModel private var overview = OverviewViewModel()
    @State private var showNew = false
    @State private var editProfile: Profile?
    @State private var working = false
    @State private var failure: AlertState?
    private let accent = Color.accentColor
    public init() {}

    public var body: some View {
        WithPerceptionTracking {
            List {
                if coordinator.profileList.isEmpty {
                    Text("暂无配置").foregroundStyle(.secondary)
                }
                ForEach(coordinator.profileList) { item in
                    HStack(spacing: 12) {
                        Button { select(item) } label: {
                            HStack(spacing: 14) {
                                Image(systemName: item.type == .remote ? "cloud" : "doc.text")
                                    .font(.title3).foregroundStyle(accent)
                                VStack(alignment: .leading, spacing: 5) {
                                    Text(item.name).font(.headline).foregroundStyle(.primary)
                                    HStack(spacing: 6) {
                                        Text(item.type == .remote ? "远程" : "本地")
                                        if item.type == .remote, let date = item.lastUpdated {
                                            Text(date, style: .relative)
                                        }
                                    }.font(.caption).foregroundStyle(.secondary)
                                }
                                Spacer()
                                if coordinator.selectedProfileID == item.id {
                                    Image(systemName: "checkmark.circle.fill").foregroundStyle(accent)
                                }
                            }.contentShape(Rectangle())
                        }.buttonStyle(.plain)
                        Button { editProfile = item.origin } label: {
                            Image(systemName: "chevron.right").foregroundStyle(.secondary)
                        }.buttonStyle(.borderless).accessibilityLabel("编辑配置")
                    }
                    .padding(.vertical, 9)
                    .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                        Button(role: .destructive) { delete(item) } label: { Label("删除", systemImage: "trash") }
                    }
                    .swipeActions(edge: .leading, allowsFullSwipe: false) {
                        if item.type == .remote {
                            Button { update([item]) } label: { Label("更新", systemImage: "arrow.clockwise") }.tint(accent)
                        }
                    }
                }
            }
            .listStyle(.insetGrouped)
            .disabled(working || overview.reasserting)
            .toolbar {
                ToolbarItemGroup(placement: .topBarTrailing) {
                    Button { showNew = true } label: { Image(systemName: "plus") }.accessibilityLabel("新建配置")
                    Button {
                        update(coordinator.profileList.filter { $0.type == .remote })
                    } label: {
                        if working { ProgressView() } else { Image(systemName: "arrow.clockwise") }
                    }
                    .accessibilityLabel("更新订阅")
                    .disabled(working || !coordinator.profileList.contains { $0.type == .remote })
                }
            }
            .sheet(isPresented: $showNew, onDismiss: { reload() }) {
                NavigationStackCompat {
                    NewProfileMenuView(onComplete: { showNew = false })
                        .environmentModel(environments)
                }
            }
            .sheet(item: $editProfile, onDismiss: { reload() }) { item in
                NavigationSheet(title: "Edit Profile") {
                    EditProfileView().environmentModel(item).environmentModel(environments)
                }
            }
            .alert($failure)
            .alert($overview.alert)
            .alert($coordinator.alert)
            .onReceive(environments.profileUpdate) { _ in reload() }
            .onReceive(environments.selectedProfileUpdate) { _ in reload() }
            .task {
                coordinator.setEnvironments(environments)
                await coordinator.reload()
            }
        }
    }

    private func reload() {
        Task { await coordinator.reload() }
    }

    private func select(_ item: ProfilePreview) {
        guard !working, item.id != coordinator.selectedProfileID else { return }
        working = true
        Task {
            defer { working = false }
            if let profile = environments.extensionProfile {
                overview.reasserting = true
                await overview.switchProfile(item.id, profile: profile, environments: environments)
            } else {
                await SharedPreferences.selectedProfileID.set(item.id)
                environments.selectedProfileUpdate.send()
            }
            await coordinator.reload()
        }
    }

    private func update(_ items: [ProfilePreview]) {
        guard !working else { return }
        working = true
        Task {
            defer { working = false }
            for item in items {
                do {
                    try await item.origin.updateRemoteProfile()
                } catch {
                    failure = AlertState(action: "update remote profile", error: error)
                    break
                }
            }
            environments.profileUpdate.send()
            await coordinator.reload()
        }
    }

    private func delete(_ item: ProfilePreview) {
        guard !working else { return }
        if item.id == coordinator.selectedProfileID,
           let profile = environments.extensionProfile, profile.status.isConnected {
            failure = AlertState(errorMessage: "请先断开连接或切换配置")
            return
        }
        working = true
        Task {
            defer { working = false }
            do {
                try await ProfileManager.delete(item.origin)
                environments.profileUpdate.send()
                await coordinator.reload()
            } catch {
                failure = AlertState(action: "delete profile", error: error)
            }
        }
    }
}
#endif
'''
edit("ApplicationLibrary/Views/Dashboard/Cards/ProfilePickerSheet.swift", profiles)
print("AnywhereX minimal interface applied")


# User-approved AnywhereX purple cube/orbit icon. Keep the upstream product
# filename, URL schemes, entitlements and signing settings unchanged.
import json
import subprocess

icon_source = Path("assets/AnywhereX-AppIcon.jpg").resolve()
icon_set = root / "SFI/Assets.xcassets/AppIcon.appiconset"
assert icon_source.is_file(), "Missing approved icon"
assert icon_set.is_dir(), "Missing SFI app icon asset catalog"
subprocess.run([
    "sips", "-s", "format", "png", "-z", "1024", "1024",
    str(icon_source), "--out", str(icon_set / "1024.png")
], check=True)
# Use the same brand in every system appearance, letting iOS apply tinting.
for filename in ("1024-dark.png", "1024-tinted.png"):
    (icon_set / filename).unlink(missing_ok=True)
(icon_set / "Contents.json").write_text(json.dumps({
    "images": [{"filename": "1024.png", "idiom": "universal",
                "platform": "ios", "size": "1024x1024"}],
    "info": {"author": "xcode", "version": 1}
}, indent=2) + "\n")
print("Approved app icon applied; original display name preserved")

# Certificate-independent App Group discovery and safe shared storage.
edit("Library/Shared/AppConfiguration.swift", lambda s: one(s, "    public static let appGroupID: String = {\n        guard let value = Bundle.main.object(forInfoDictionaryKey: \"AppGroupIdentifier\") as? String else {\n            fatalError(\"Missing AppGroupIdentifier in Info.plist\")\n        }\n        return value\n    }()", "    public static let appGroupID: String = {\n        let configured = Bundle.main.object(forInfoDictionaryKey: \"AppGroupIdentifier\") as? String ?? \"\"\n        #if os(iOS)\n        return resolveIOSAppGroup(configured: configured)\n        #else\n        return configured\n        #endif\n    }()\n\n    #if os(iOS)\n    // The profile provides candidates, not proof of an actual entitlement.\n    // FileManager verifies access in the current signed process.\n    private static func profileGroups(_ bundle: URL) -> Set<String>? {\n        let profile = bundle.appendingPathComponent(\"embedded.mobileprovision\")\n        guard let data = try? Data(contentsOf: profile),\n              let start = data.range(of: Data(\"<plist\".utf8)),\n              let end = data.range(of: Data(\"</plist>\".utf8), options: .backwards),\n              start.lowerBound < end.upperBound,\n              let plist = try? PropertyListSerialization.propertyList(\n                from: data.subdata(in: start.lowerBound..<end.upperBound),\n                options: [], format: nil\n              ) as? [String: Any],\n              let entitlements = plist[\"Entitlements\"] as? [String: Any]\n        else { return nil }\n        let groups = entitlements[\"com.apple.security.application-groups\"] as? [String] ?? []\n        return Set(groups.filter { $0.hasPrefix(\"group.\") && !$0.contains(\"*\") })\n    }\n\n    private static func resolveIOSAppGroup(configured: String) -> String {\n        let current = Bundle.main.bundleURL\n        let host: URL\n        if current.pathExtension == \"appex\" {\n            host = current.deletingLastPathComponent().deletingLastPathComponent()\n        } else {\n            host = current\n        }\n        let tunnel = host.appendingPathComponent(\"PlugIns/Extension.appex\", isDirectory: true)\n        let hostGroups = profileGroups(host)\n        let tunnelGroups = profileGroups(tunnel)\n        let ownGroups = profileGroups(current)\n        var candidates = Set<String>()\n        if let hostGroups, let tunnelGroups {\n            candidates = hostGroups.intersection(tunnelGroups)\n        } else {\n            candidates = ownGroups ?? hostGroups ?? tunnelGroups ?? []\n        }\n        if let ownGroups {\n            candidates.formIntersection(ownGroups)\n        }\n        // The configured identifier remains useful for official/no-profile\n        // installations; it never grants access by itself.\n        if !configured.isEmpty && (ownGroups == nil || candidates.contains(configured)) {\n            candidates.insert(configured)\n        }\n        let ordered = candidates.sorted { lhs, rhs in\n            if lhs == rhs { return false }\n            if lhs == configured { return true }\n            if rhs == configured { return false }\n            return lhs < rhs\n        }\n        for group in ordered {\n            if FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: group) != nil {\n                return group\n            }\n        }\n        return configured\n    }\n    #endif"))
edit("Library/Shared/FilePath.swift", lambda s: one(s, "        public static let sharedDirectory = defaultSharedDirectory!", "        public static var hasSharedContainer: Bool { defaultSharedDirectory != nil }\n        public static let sharedDirectory: URL = {\n            let base = defaultSharedDirectory\n                ?? FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first\n                ?? FileManager.default.temporaryDirectory\n            // Keep the data and UNIX command socket separate from the old app.\n            // A short namespace avoids exceeding the sockaddr_un path limit.\n            let directory = base.appendingPathComponent(\"vpsx\", isDirectory: true)\n            try? FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)\n            return directory\n        }()"))
edit("Library/Network/ExtensionProfile.swift", lambda s: one(s, "        guard let manager else { return }\n        try await fetchProfile()", "        guard let manager else { return }\n        #if os(iOS)\n        guard FilePath.hasSharedContainer else {\n            throw NSError(domain: \"ExtensionProfile\", code: -1, userInfo: [\n                NSLocalizedDescriptionKey: \"签名未授权可用的共享 App Group，无法启动 VPN。\"\n            ])\n        }\n        #endif\n        try await fetchProfile()"))
edit("Library/Network/ExtensionProfile.swift", lambda s: one(s, "        let profileID = await SharedPreferences.selectedProfileID.get()\n        guard let profile = try await ProfileManager.get(profileID) else {", "        #if os(iOS)\n        options[\"appGroupID\"] = NSString(string: FilePath.groupName)\n        #endif\n        let profileID = await SharedPreferences.selectedProfileID.get()\n        guard let profile = try await ProfileManager.get(profileID) else {"))
edit("Library/Network/ExtensionProvider.swift", lambda s: one(s, "    override open func startTunnel(options startOptions: [String: NSObject]?) async throws {\n        let basePath: String", "    override open func startTunnel(options startOptions: [String: NSObject]?) async throws {\n        #if os(iOS)\n        guard FilePath.hasSharedContainer else {\n            throw ExtensionStartupError(\"(packet-tunnel) signing has no accessible App Group\")\n        }\n        if let expected = startOptions?[\"appGroupID\"] as? String, expected != FilePath.groupName {\n            throw ExtensionStartupError(\"(packet-tunnel) App Group differs between app and extension\")\n        }\n        #endif\n        let basePath: String"))
print("Dynamic App Group and tunnel consistency checks applied")

# This unsigned IPA is for personal sideloading, not App Store distribution.
# Keep Release optimization and ordinary Network Extension permissions.
edit("Library/Shared/Variant.swift", lambda s: one(s, "#if os(macOS) || DEBUG || JAILBREAK || TESTFLIGHT", "#if os(macOS) || DEBUG || JAILBREAK || TESTFLIGHT || (os(iOS) && VPSX_SIDELOAD)"))
print("Personal sideload distribution condition applied")

# iOS local profile import: native copy picker, eager content capture, upstream validation.
edit("ApplicationLibrary/Views/Profile/NewProfileMenuView.swift", lambda s: one(s, "    @State private var manualCreateSucceeded = false", "    @State private var manualCreateSucceeded = false\n    #if os(iOS)\n    @State private var copiedFileResult: Result<VPSXCopiedProfileFile, Error>?\n    #endif"))
edit("ApplicationLibrary/Views/Profile/NewProfileMenuView.swift", lambda s: one(s, "        #if !os(tvOS)\n            .fileImporter(\n                isPresented: $showFileImporter,\n                allowedContentTypes: Self.importContentTypes,\n                allowsMultipleSelection: false\n            ) { result in\n                handleFileImport(result)\n            }\n            .sheet(isPresented: $showQRScanner)", "        #if os(iOS)\n            .sheet(isPresented: $showFileImporter, onDismiss: {\n                if let result = copiedFileResult {\n                    copiedFileResult = nil\n                    handleCopiedFile(result)\n                }\n            }) {\n                VPSXCopyPicker(contentTypes: Self.importContentTypes + [.json, .data], onResult: { result in\n                    copiedFileResult = result\n                    showFileImporter = false\n                })\n            }\n        #endif\n        #if !os(tvOS)\n            .sheet(isPresented: $showQRScanner)"))
edit("ApplicationLibrary/Views/Profile/NewProfileMenuView.swift", lambda s: one(s, "    #if !os(tvOS)\n        private func handleFileImport(_ result: Result<[URL], Error>) {", "    #if os(iOS)\n        private func handleCopiedFile(_ result: Result<VPSXCopiedProfileFile, Error>) {\n            do {\n                let file = try result.get()\n                if file.url.pathExtension.lowercased() != \"bpf\" {\n                    guard let text = String(data: file.data, encoding: .utf8) else {\n                        throw CocoaError(.fileReadInapplicableStringEncoding)\n                    }\n                    localImportRequest = NewProfileView.LocalImportRequest(\n                        name: file.url.deletingPathExtension().lastPathComponent,\n                        fileURL: file.url, fileContent: text\n                    )\n                    return\n                }\n                let content = try LibboxProfileContent.from(file.data)\n                alert = AlertState(\n                    title: String(localized: \"Import Profile\"),\n                    message: String(localized: \"Are you sure to import profile \\(content.name)?\"),\n                    primaryButton: .default(String(localized: \"Import\")) {\n                        Task {\n                            do {\n                                try await content.importProfile()\n                                environments.profileUpdate.send()\n                                complete()\n                            } catch {\n                                alert = AlertState(action: \"import profile\", error: error)\n                            }\n                        }\n                    },\n                    secondaryButton: .cancel()\n                )\n            } catch {\n                alert = AlertState(action: \"read imported profile file\", error: error)\n            }\n        }\n    #endif\n\n    #if !os(tvOS)\n        private func handleFileImport(_ result: Result<[URL], Error>) {"))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, "import SwiftUI\n", "import SwiftUI\n#if os(iOS)\nimport UIKit\nimport UniformTypeIdentifiers\n#endif\n"))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, "    @StateModel private var viewModel: NewProfileViewModel", "    @StateModel private var viewModel: NewProfileViewModel\n    #if os(iOS)\n    @State private var copiedFileResult: Result<VPSXCopiedProfileFile, Error>?\n    #endif"))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, "        public let fileURL: URL\n\n        public init(name: String, fileURL: URL) {\n            self.name = name\n            self.fileURL = fileURL\n        }", "        public let fileURL: URL\n        public let fileContent: String?\n\n        public init(name: String, fileURL: URL, fileContent: String? = nil) {\n            self.name = name\n            self.fileURL = fileURL\n            self.fileContent = fileContent\n        }"))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, "            #if os(iOS)\n                .fileImporter(\n                    isPresented: $viewModel.pickerPresented,\n                    allowedContentTypes: [.json],\n                    allowsMultipleSelection: false\n                ) { result in\n                    do {\n                        let urls = try result.get()\n                        if !urls.isEmpty {\n                            viewModel.fileURL = urls[0]\n                        }\n                    } catch {\n                        viewModel.alert = AlertState(action: \"read imported profile file\", error: error)\n                        return\n                    }\n                }\n            #endif", "            #if os(iOS)\n                .sheet(isPresented: $viewModel.pickerPresented, onDismiss: {\n                    guard let result = copiedFileResult else { return }\n                    copiedFileResult = nil\n                    do {\n                        let file = try result.get()\n                        guard let text = String(data: file.data, encoding: .utf8) else {\n                            throw CocoaError(.fileReadInapplicableStringEncoding)\n                        }\n                        viewModel.fileURL = file.url\n                        viewModel.fileContent = text\n                    } catch {\n                        viewModel.fileURL = nil\n                        viewModel.fileContent = nil\n                        viewModel.alert = AlertState(action: \"read imported profile file\", error: error)\n                    }\n                }) {\n                    VPSXCopyPicker(contentTypes: [.json, .data], onResult: { result in\n                        copiedFileResult = result\n                        viewModel.pickerPresented = false\n                    })\n                }\n            #endif"))
edit("ApplicationLibrary/Views/Profile/NewProfileViewModel.swift", lambda s: one(s, "    public var fileURL: URL?", "    public var fileURL: URL?\n    public var fileContent: String?"))
edit("ApplicationLibrary/Views/Profile/NewProfileViewModel.swift", lambda s: one(s, "            fileURL = localImportRequest.fileURL", "            fileURL = localImportRequest.fileURL\n            fileContent = localImportRequest.fileContent"))
edit("ApplicationLibrary/Views/Profile/NewProfileViewModel.swift", lambda s: one(s, "        fileURL = nil\n        remotePath = \"\"", "        fileURL = nil\n        fileContent = nil\n        remotePath = \"\""))
edit("ApplicationLibrary/Views/Profile/NewProfileViewModel.swift", lambda s: one(s, "        let fileURL = await fileURL\n", "        let fileURL = await fileURL\n        let importedFileContent = await fileContent\n"))
edit("ApplicationLibrary/Views/Profile/NewProfileViewModel.swift", lambda s: one(s, "                    guard let fileURL else {\n                        throw NSError(domain: \"NewProfileViewModel\", code: 0, userInfo: [NSLocalizedDescriptionKey: String(localized: \"Missing file\")])\n                    }\n                    configContent = try fileURL.withRequiredSecurityScopedAccess(\n                        or: NSError(domain: \"NewProfileViewModel\", code: 0, userInfo: [NSLocalizedDescriptionKey: String(localized: \"Missing access to selected file\")])\n                    ) {\n                        try String(contentsOf: fileURL)\n                    }", "                    if let importedFileContent {\n                        configContent = importedFileContent\n                    } else {\n                        guard let fileURL else {\n                            throw NSError(domain: \"NewProfileViewModel\", code: 0, userInfo: [NSLocalizedDescriptionKey: String(localized: \"Missing file\")])\n                        }\n                        configContent = try fileURL.withRequiredSecurityScopedAccess(\n                            or: NSError(domain: \"NewProfileViewModel\", code: 0, userInfo: [NSLocalizedDescriptionKey: String(localized: \"Missing access to selected file\")])\n                        ) {\n                            try String(contentsOf: fileURL)\n                        }\n                    }"))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: s + "\n\n#if os(iOS)\nstruct VPSXCopiedProfileFile {\n    let url: URL\n    let data: Data\n}\n\n@MainActor\nstruct VPSXCopyPicker: UIViewControllerRepresentable {\n    let contentTypes: [UTType]\n    let onResult: (Result<VPSXCopiedProfileFile, Error>?) -> Void\n\n    func makeCoordinator() -> Coordinator {\n        Coordinator(onResult: onResult)\n    }\n\n    func makeUIViewController(context: Context) -> UIDocumentPickerViewController {\n        let picker = UIDocumentPickerViewController(forOpeningContentTypes: contentTypes, asCopy: true)\n        picker.allowsMultipleSelection = false\n        picker.delegate = context.coordinator\n        return picker\n    }\n\n    func updateUIViewController(_ controller: UIDocumentPickerViewController, context: Context) {}\n\n    @MainActor\n    final class Coordinator: NSObject, UIDocumentPickerDelegate {\n        let onResult: (Result<VPSXCopiedProfileFile, Error>?) -> Void\n\n        init(onResult: @escaping (Result<VPSXCopiedProfileFile, Error>?) -> Void) {\n            self.onResult = onResult\n        }\n\n        func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {\n            guard let url = urls.first else {\n                onResult(nil)\n                return\n            }\n            do {\n                // Read the system-created local copy before the picker dismisses.\n                let data = try Data(contentsOf: url)\n                onResult(.success(VPSXCopiedProfileFile(url: url, data: data)))\n            } catch {\n                onResult(.failure(error))\n            }\n        }\n\n        func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {\n            onResult(nil)\n        }\n    }\n}\n#endif\n")
print("iOS local profile copy import applied to both entry points")

# Approved single-screen dashboard; reuse existing configuration and diagnostic sheets.
edit("SFI/MainView.swift", lambda s: one(s, "    private var rootContent: some View {\n        tabViewContent\n    }", "    private var rootContent: some View {\n        NavigationStackCompat {\n            tabContent(for: .dashboard)\n        }\n        .tint(Color.accentColor)\n    }"))
edit("SFI/MainView.swift", lambda s: one(s, "            DashboardView()\n                .navigationTitle(\"SingBox\")", "            VPSXHomeView(onConfigure: { diagnosticPage = .dashboard; showDiagnostics = true })\n                .navigationTitle(\"SingBox\")"))
edit("SFI/MainView.swift", lambda s: one(s, "                        Menu {\n                            Button { diagnosticPage = .logs; showDiagnostics = true } label: {", "                        Menu {\n                            Button { diagnosticPage = .dashboard; showDiagnostics = true } label: {\n                                Label(\"配置管理\", systemImage: \"doc.text\")\n                            }\n                            Button { diagnosticPage = .logs; showDiagnostics = true } label: {"))
edit("SFI/MainView.swift", lambda s: one(s, "                    diagnosticPage.contentView\n                        .navigationTitle(diagnosticPage == .logs ? \"日志\" : diagnosticPage.title)", "                    Group {\n                        if diagnosticPage == .dashboard {\n                            MinimalSubscriptionsView()\n                        } else {\n                            diagnosticPage.contentView\n                        }\n                    }\n                        .navigationTitle(diagnosticPage == .dashboard ? \"配置管理\" : diagnosticPage == .logs ? \"日志\" : diagnosticPage == .connections ? \"当前连接\" : diagnosticPage.title)"))
edit("SFI/MainView.swift", lambda s: one(s, "Label(\"连接记录\", systemImage: \"list.bullet\")", "Label(\"当前连接\", systemImage: \"list.bullet\")"))
edit("ApplicationLibrary/Views/Dashboard/Overview/OverviewView.swift", lambda s: s + "\n\n#if os(iOS)\nimport Network\nimport UIKit\n\n@MainActor\npublic struct VPSXHomeView: View {\n    @EnvironmentModel private var environments: ExtensionEnvironments\n    @Environment(\\.scenePhase) private var scenePhase\n    @StateModel private var dashboard = DashboardViewModel()\n    @State private var alert: AlertState?\n    @State private var busy = false\n    @State private var selectedGroup: String?\n    @State private var entryAddress = \"—\"\n    @State private var exitIP = \"—\"\n    @State private var exitRegion = \"\"\n    @State private var ipChecking = false\n    @State private var ipGeneration = 0\n    @State private var lastConnection: Date?\n    private let onConfigure: () -> Void\n    private let accent = Color.accentColor\n\n    public init(onConfigure: @escaping () -> Void) {\n        self.onConfigure = onConfigure\n    }\n\n    private var client: CommandClient { environments.commandClient }\n    private var status: NEVPNStatus { environments.extensionProfile?.status ?? .invalid }\n    private var connected: Bool { status == .connected }\n    private var currentProfile: ProfilePreview? {\n        dashboard.profileList.first { $0.id == dashboard.selectedProfileID }\n    }\n    private var groups: [OutboundGroup] { client.groups ?? [] }\n    private var statusText: String {\n        switch status {\n        case .connected: return \"已连接\"\n        case .connecting: return \"正在连接\"\n        case .disconnecting: return \"正在断开\"\n        case .reasserting: return \"正在重连\"\n        default: return dashboard.profileList.isEmpty ? \"尚未配置\" : \"未连接\"\n        }\n    }\n\n    public var body: some View {\n        WithPerceptionTracking {\n            @Bindable var environments = environments\n            GeometryReader { geometry in\n                ScrollView {\n                    VStack(spacing: 12) {\n                        powerArea\n                            .padding(.top, connected ? 16 : max(70, geometry.size.height * 0.22))\n                            .padding(.bottom, connected ? 10 : 0)\n                        if connected {\n                            modeControl\n                            configurationCard\n                            strategyCard\n                            networkCard\n                            trafficCard\n                        }\n                    }\n                    .padding(.horizontal, 16)\n                    .padding(.bottom, 28)\n                    .frame(maxWidth: 600)\n                    .frame(maxWidth: .infinity)\n                }\n            }\n            .background(Color(uiColor: .systemBackground))\n            .tint(accent)\n            .alert($alert)\n            .sheet(item: $environments.pendingImportRemoteProfile) { request in\n                NavigationSheet(title: \"Import Profile\", onDismiss: { environments.profileUpdate.send() }, content: {\n                    NewProfileView(.init(name: request.name, url: request.url))\n                        .environmentModel(environments)\n                })\n            }\n            .sheet(isPresented: Binding(\n                get: { selectedGroup != nil },\n                set: { if !$0 { selectedGroup = nil } }\n            )) {\n                NavigationStackCompat {\n                    groupPicker\n                        .navigationTitle(\"选择节点\")\n                        .navigationBarTitleDisplayMode(.inline)\n                        .toolbar {\n                            ToolbarItem(placement: .cancellationAction) {\n                                Button(\"完成\") { selectedGroup = nil }\n                            }\n                        }\n                }\n            }\n            .task {\n                dashboard.setEnvironments(environments)\n                await dashboard.reload()\n                environments.connect()\n                if connected { refreshNetwork() }\n            }\n            .onChangeCompat(of: scenePhase) { phase in\n                if phase == .active { environments.connect() }\n            }\n            .onChangeCompat(of: status) { value in\n                if value == .connected {\n                    environments.connect()\n                    refreshNetwork()\n                } else {\n                    invalidateNetwork()\n                    selectedGroup = nil\n                    if value == .disconnected && lastConnection != nil {\n                        lastConnection = nil\n                    }\n                }\n            }\n            .onChangeCompat(of: client.clashMode) { _ in\n                if connected { invalidateNetwork(); refreshNetwork() }\n            }\n            .onChangeCompat(of: groups.map { $0.tag + \":\" + $0.selected }) { _ in\n                if connected { invalidateNetwork(); refreshNetwork() }\n            }\n            .onReceive(environments.profileUpdate) { _ in\n                Task { await dashboard.reload(); if connected { refreshNetwork() } }\n            }\n            .onReceive(environments.selectedProfileUpdate) { _ in\n                Task { await dashboard.updateSelectedProfile(); if connected { invalidateNetwork(); refreshNetwork() } }\n            }\n        }\n    }\n\n    private var powerArea: some View {\n        VStack(spacing: 12) {\n            Button {\n                toggle()\n            } label: {\n                VStack(spacing: 9) {\n                    if busy || status == .connecting || status == .disconnecting || status == .reasserting {\n                        ProgressView().tint(accent)\n                    } else {\n                        Image(systemName: \"power\")\n                            .font(.system(size: connected ? 44 : 62, weight: .medium))\n                    }\n                    if connected {\n                        if let date = environments.extensionProfile?.connectedDate {\n                            Text(date, style: .timer)\n                                .font(.system(size: 21, weight: .medium, design: .monospaced))\n                        }\n                        Text(currentProfile?.name ?? \"—\")\n                            .font(.subheadline.weight(.medium)).lineLimit(1)\n                    }\n                }\n                .foregroundStyle(accent)\n                .frame(width: connected ? 158 : 204, height: connected ? 158 : 204)\n                .background(accent.opacity(connected ? 0.09 : 0.08), in: Circle())\n                .overlay(Circle().strokeBorder(accent.opacity(0.22), lineWidth: 1.5))\n                .shadow(color: accent.opacity(connected ? 0.13 : 0.03), radius: 14, y: 4)\n                .contentShape(Circle())\n            }\n            .buttonStyle(.plain)\n            .disabled(busy || dashboard.isLoading || environments.extensionProfileLoading || status == .connecting || status == .disconnecting || status == .reasserting)\n            .accessibilityLabel(connected ? \"断开连接\" : \"连接\")\n            HStack(spacing: 7) {\n                if connected { Circle().fill(Color.green).frame(width: 8, height: 8) }\n                Text(statusText).font(.title3.weight(.semibold))\n            }\n        }\n        .frame(maxWidth: .infinity)\n    }\n\n    private func toggle() {\n        guard !busy else { return }\n        if dashboard.profileList.isEmpty {\n            alert = AlertState(title: \"请先配置\", message: \"添加本地配置或远程订阅后即可连接。\",\n                primaryButton: .default(\"配置管理\", action: onConfigure), secondaryButton: .cancel())\n            return\n        }\n        busy = true\n        Task {\n            defer { busy = false }\n            do {\n                if environments.extensionProfile == nil {\n                    try await ExtensionProfile.install()\n                    await environments.reload()\n                }\n                guard let profile = environments.extensionProfile else {\n                    throw NSError(domain: \"VPSXHome\", code: 1, userInfo: [NSLocalizedDescriptionKey: \"VPN 配置未安装\"])\n                }\n                if profile.status.isConnected {\n                    try await profile.stop()\n                } else {\n                    try await profile.start()\n                    lastConnection = Date()\n                }\n            } catch {\n                alert = AlertState(action: \"连接服务\", error: error)\n            }\n        }\n    }\n\n    private var modeControl: some View {\n        HStack(spacing: 5) {\n            ForEach([\"global\", \"rule\", \"direct\"], id: \\.self) { name in\n                let actual = client.clashModeList.first { $0.lowercased() == name }\n                let active = actual != nil && client.clashMode.lowercased() == name\n                Button {\n                    guard let actual else { return }\n                    Task {\n                        do {\n                            try await BlockingIO.run {\n                                try CommandTarget.standaloneClient().setClashMode(actual)\n                            }\n                        } catch { alert = AlertState(action: \"切换模式\", error: error) }\n                    }\n                } label: {\n                    Label(name == \"global\" ? \"全局\" : name == \"rule\" ? \"规则\" : \"直连\",\n                          systemImage: name == \"global\" ? \"globe\" : name == \"rule\" ? \"point.3.connected.trianglepath.dotted\" : \"link\")\n                        .font(.subheadline.weight(.semibold))\n                        .foregroundStyle(active ? Color.white : actual == nil ? Color.secondary.opacity(0.45) : accent)\n                        .frame(maxWidth: .infinity)\n                        .frame(height: 40)\n                        .background(active ? accent : Color.clear, in: Capsule())\n                }\n                .buttonStyle(.plain)\n                .disabled(actual == nil)\n            }\n        }\n        .padding(5)\n        .background(accent.opacity(0.07), in: Capsule())\n        .accessibilityLabel(\"代理模式\")\n    }\n\n    private var configurationCard: some View {\n        Button(action: onConfigure) {\n            HStack(spacing: 14) {\n                glyph(\"doc.text\")\n                VStack(alignment: .leading, spacing: 4) {\n                    Text(\"当前配置\").font(.caption).foregroundStyle(.secondary)\n                    Text(currentProfile?.name ?? \"—\").font(.headline).foregroundStyle(.primary)\n                    if let currentProfile {\n                        Text(currentProfile.type == .remote ? \"远程订阅\" : currentProfile.type == .icloud ? \"iCloud\" : \"本地配置\")\n                            .font(.caption).foregroundStyle(.secondary)\n                    }\n                }\n                Spacer()\n                chevron\n            }\n            .frame(maxWidth: .infinity, alignment: .leading)\n            .padding(16)\n            .modifier(VPSXCard())\n        }\n        .buttonStyle(.plain)\n    }\n\n    private var strategyCard: some View {\n        VStack(alignment: .leading, spacing: 10) {\n            HStack {\n                glyph(\"square.3.layers.3d\")\n                VStack(alignment: .leading, spacing: 3) {\n                    Text(\"策略与节点\").font(.headline)\n                    Text(\"\\(groups.count) 个策略组\").font(.caption).foregroundStyle(.secondary)\n                }\n                Spacer()\n                Button {\n                    let tags = groups.map(\\.tag)\n                    Task {\n                        do {\n                            try await BlockingIO.run {\n                                let command = try CommandTarget.standaloneClient()\n                                for tag in tags { try command.urlTest(tag) }\n                            }\n                        } catch { alert = AlertState(action: \"延迟测试\", error: error) }\n                    }\n                } label: {\n                    Image(systemName: \"speedometer\").font(.title3).foregroundStyle(accent)\n                }\n                .buttonStyle(.plain)\n                .disabled(!client.isConnected || groups.isEmpty)\n                .accessibilityLabel(\"测试全部策略组延迟\")\n            }\n            if groups.isEmpty {\n                Text(client.isConnected ? \"暂无策略组\" : \"正在读取策略\").font(.subheadline).foregroundStyle(.secondary)\n            }\n            ForEach(groups, id: \\.tag) { group in\n                Divider()\n                Button {\n                    selectedGroup = group.tag\n                } label: {\n                    HStack(spacing: 8) {\n                        Text(group.tag).font(.subheadline.weight(.semibold)).foregroundStyle(.primary)\n                            .frame(maxWidth: .infinity, alignment: .leading).lineLimit(1)\n                        Text(group.selected.isEmpty ? \"—\" : group.selected)\n                            .font(.subheadline).foregroundStyle(.secondary)\n                            .frame(maxWidth: .infinity, alignment: .trailing).lineLimit(1)\n                        latency(group.items.first { $0.tag == group.selected })\n                        chevron\n                    }\n                    .frame(minHeight: 36)\n                    .contentShape(Rectangle())\n                }\n                .buttonStyle(.plain)\n            }\n        }\n        .padding(16)\n        .modifier(VPSXCard())\n    }\n\n    private var groupPicker: some View {\n        WithPerceptionTracking {\n            if let tag = selectedGroup, let group = groups.first(where: { $0.tag == tag }) {\n                List {\n                    Section {\n                        ForEach(group.items, id: \\.tag) { item in\n                            Button {\n                                guard group.selectable else { return }\n                                let itemTag = item.tag\n                                Task {\n                                    do {\n                                        try await BlockingIO.run {\n                                            try CommandTarget.standaloneClient().selectOutbound(tag, outboundTag: itemTag)\n                                        }\n                                        selectedGroup = nil\n                                    } catch { alert = AlertState(action: \"切换节点\", error: error) }\n                                }\n                            } label: {\n                                HStack {\n                                    VStack(alignment: .leading, spacing: 4) {\n                                        Text(item.tag).font(.headline).foregroundStyle(.primary)\n                                        Text(item.displayType).font(.caption).foregroundStyle(.secondary)\n                                    }\n                                    Spacer()\n                                    latency(item)\n                                    if item.tag == group.selected {\n                                        Image(systemName: \"checkmark.circle.fill\").foregroundStyle(accent)\n                                    }\n                                }\n                                .frame(minHeight: 48)\n                            }\n                            .disabled(!group.selectable)\n                        }\n                    } header: { Text(tag) }\n                }\n                .toolbar {\n                    ToolbarItem(placement: .primaryAction) {\n                        Button {\n                            Task {\n                                do { try await BlockingIO.run { try CommandTarget.standaloneClient().urlTest(tag) } }\n                                catch { alert = AlertState(action: \"延迟测试\", error: error) }\n                            }\n                        } label: { Image(systemName: \"speedometer\") }\n                    }\n                }\n                .alert($alert)\n            } else {\n                Text(\"策略组已不可用\").foregroundStyle(.secondary)\n            }\n        }\n    }\n\n    private var networkCard: some View {\n        VStack(alignment: .leading, spacing: 12) {\n            HStack {\n                glyph(\"location\")\n                Text(\"网络地址\").font(.headline)\n                Spacer()\n                Button { refreshNetwork() } label: {\n                    if ipChecking { ProgressView() }\n                    else { Image(systemName: \"arrow.clockwise\").foregroundStyle(accent) }\n                }\n                .buttonStyle(.plain)\n                .disabled(ipChecking)\n                .accessibilityLabel(\"刷新 IP\")\n            }\n            HStack(alignment: .top, spacing: 10) {\n                VStack(alignment: .leading, spacing: 5) {\n                    Text(\"入口地址（配置）\").font(.caption).foregroundStyle(.secondary)\n                    Text(entryAddress).font(.subheadline.weight(.semibold)).textSelection(.enabled)\n                }.frame(maxWidth: .infinity, alignment: .leading)\n                Divider()\n                VStack(alignment: .leading, spacing: 5) {\n                    Text(\"出口 IP（检测）\").font(.caption).foregroundStyle(.secondary)\n                    Text(exitIP).font(.subheadline.weight(.semibold)).textSelection(.enabled)\n                    if !exitRegion.isEmpty {\n                        Text(exitRegion).font(.caption).foregroundStyle(.secondary)\n                    }\n                }.frame(maxWidth: .infinity, alignment: .leading)\n            }.fixedSize(horizontal: false, vertical: true)\n        }\n        .padding(16)\n        .modifier(VPSXCard())\n    }\n\n    private var trafficCard: some View {\n        VStack(alignment: .leading, spacing: 11) {\n            HStack(spacing: 12) {\n                glyph(\"chart.line.uptrend.xyaxis\")\n                Text(\"实时流量\").font(.headline)\n                Spacer()\n            }\n            MinimalTrafficCard(client: client, connected: connected)\n        }\n        .padding(16)\n        .modifier(VPSXCard())\n    }\n\n    private func glyph(_ symbol: String) -> some View {\n        Image(systemName: symbol)\n            .font(.system(size: 23, weight: .medium))\n            .foregroundStyle(accent)\n            .frame(width: 40, height: 40)\n    }\n\n    private var chevron: some View {\n        Image(systemName: \"chevron.right\").font(.caption.weight(.semibold)).foregroundStyle(accent.opacity(0.7))\n    }\n\n    private func latency(_ item: OutboundGroupItem?) -> some View {\n        Text(item.map { $0.urlTestDelay > 0 ? \"\\($0.urlTestDelay) ms\" : \"—\" } ?? \"—\")\n            .font(.caption.weight(.semibold).monospacedDigit())\n            .foregroundStyle(accent)\n            .padding(.horizontal, 8).padding(.vertical, 5)\n            .background(accent.opacity(0.09), in: Capsule())\n    }\n\n    private func invalidateNetwork() {\n        ipGeneration += 1\n        ipChecking = false\n        entryAddress = \"—\"\n        exitIP = \"—\"\n        exitRegion = \"\"\n    }\n\n    private func refreshNetwork() {\n        guard connected, !ipChecking else { return }\n        ipGeneration += 1\n        let generation = ipGeneration\n        let selected = currentProfile?.origin\n        let routeGroups = groups\n        let mode = client.clashMode.lowercased()\n        ipChecking = true\n        Task {\n            defer { if generation == ipGeneration { ipChecking = false } }\n            if let selected, let content = try? await selected.readAsync(),\n               let config = try? JSONSerialization.jsonObject(with: Data(content.utf8)) as? [String: Any] {\n                let outbounds = config[\"outbounds\"] as? [[String: Any]] ?? []\n                let route = config[\"route\"] as? [String: Any]\n                var tag = mode == \"global\" ? (routeGroups.first { $0.tag.lowercased() == \"global\" }?.tag ?? \"\") :\n                    (route?[\"final\"] as? String ?? outbounds.first?[\"tag\"] as? String ?? \"\")\n                var visited = Set<String>()\n                var address = \"—\"\n                if mode == \"direct\" { address = \"直连\" }\n                else {\n                    while !tag.isEmpty && visited.insert(tag).inserted {\n                        if let group = routeGroups.first(where: { $0.tag == tag }) {\n                            tag = group.selected\n                            continue\n                        }\n                        guard let outbound = outbounds.first(where: { $0[\"tag\"] as? String == tag }) else { break }\n                        if outbound[\"type\"] as? String == \"direct\" { address = \"直连\"; break }\n                        if let server = outbound[\"server\"] as? String { address = server; break }\n                        break\n                    }\n                }\n                if generation == ipGeneration { entryAddress = address }\n            }\n            guard generation == ipGeneration else { return }\n            do {\n                var request = URLRequest(url: URL(string: \"https://ipwho.is/\")!)\n                request.timeoutInterval = 10\n                request.cachePolicy = .reloadIgnoringLocalCacheData\n                let (data, response) = try await URLSession.shared.data(for: request)\n                guard (response as? HTTPURLResponse)?.statusCode == 200,\n                      let payload = try JSONSerialization.jsonObject(with: data) as? [String: Any],\n                      payload[\"success\"] as? Bool == true,\n                      let ip = payload[\"ip\"] as? String,\n                      IPv4Address(ip) != nil || IPv6Address(ip) != nil\n                else { throw CocoaError(.fileReadCorruptFile) }\n                guard generation == ipGeneration, connected else { return }\n                exitIP = ip\n                exitRegion = [payload[\"city\"] as? String, payload[\"country\"] as? String].compactMap { $0 }.filter { !$0.isEmpty }.joined(separator: \" · \")\n            } catch {\n                if generation == ipGeneration { exitIP = \"检测失败\"; exitRegion = \"点击刷新重试\" }\n            }\n        }\n    }\n}\n\nprivate struct VPSXCard: ViewModifier {\n    func body(content: Content) -> some View {\n        content\n            .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))\n            .overlay(RoundedRectangle(cornerRadius: 22).strokeBorder(Color.accentColor.opacity(0.10), lineWidth: 1))\n            .shadow(color: Color.accentColor.opacity(0.06), radius: 8, y: 3)\n    }\n}\n#endif\n")
print('VPSX_SINGLE_HOME_APPLIED')

# Shared appearance: one native iOS accent for the home, sheets and settings.
edit("SFI/Application.swift", lambda s: one(s, "            MainView()\n", "            MainView()\n                .tint(Color.accentColor)\n"))
edit("ApplicationLibrary/Views/Log/LogView.swift", lambda s: one(s, "button.tintColor = colorScheme == .dark ? .white : .black", "button.tintColor = UIColor(named: \"AccentColor\") ?? UIColor.systemPurple"))
edit("ApplicationLibrary/Views/Log/LogView.swift", lambda s: one(s, "uiView.tintColor = colorScheme == .dark ? .white : .black", "uiView.tintColor = UIColor(named: \"AccentColor\") ?? UIColor.systemPurple"))
edit("ApplicationLibrary/Views/Connections/ConnectionListView.swift", lambda s: one(s, "button.tintColor = colorScheme == .dark ? .white : .black", "button.tintColor = UIColor(named: \"AccentColor\") ?? UIColor.systemPurple"))
edit("ApplicationLibrary/Views/Connections/ConnectionListView.swift", lambda s: one(s, "uiView.tintColor = colorScheme == .dark ? .white : .black", "uiView.tintColor = UIColor(named: \"AccentColor\") ?? UIColor.systemPurple"))
(root / "SFI/Assets.xcassets/AccentColor.colorset/Contents.json").write_text("{\n  \"colors\": [\n    {\n      \"color\": {\n        \"color-space\": \"srgb\",\n        \"components\": {\n          \"alpha\": \"1.000\",\n          \"red\": \"0.520\",\n          \"green\": \"0.420\",\n          \"blue\": \"0.680\"\n        }\n      },\n      \"idiom\": \"universal\"\n    },\n    {\n      \"color\": {\n        \"color-space\": \"srgb\",\n        \"components\": {\n          \"alpha\": \"1.000\",\n          \"red\": \"0.720\",\n          \"green\": \"0.640\",\n          \"blue\": \"0.850\"\n        }\n      },\n      \"idiom\": \"universal\",\n      \"appearances\": [\n        {\n          \"appearance\": \"luminosity\",\n          \"value\": \"dark\"\n        }\n      ]\n    }\n  ],\n  \"info\": {\n    \"author\": \"xcode\",\n    \"version\": 1\n  }\n}\n")
print('VPSX_GLOBAL_ACCENT_APPLIED')

# Approved iOS client pruning, stage 1. No Go/core changes.
(root / "SFI/MainView.swift").write_text("import ApplicationLibrary\nimport Libbox\nimport Library\nimport NetworkExtension\nimport Perception\nimport SwiftUI\n\nstruct MainView: View {\n    @Environment(\\.scenePhase) private var scenePhase\n    @EnvironmentModel private var environments: ExtensionEnvironments\n    @State private var selection: NavigationPage = .dashboard\n    @State private var importProfile: LibboxProfileContent?\n    @State private var importRemoteProfile: LibboxImportRemoteProfile?\n    @State private var alert: AlertState?\n    @State private var presented: Destination?\n\n    private enum Destination: String, Identifiable {\n        case configurations, logs, connections, settings, diagnostics\n        var id: Self { self }\n        var title: String {\n            switch self {\n            case .configurations: return \"配置管理\"\n            case .logs: return \"日志\"\n            case .connections: return \"当前连接\"\n            case .settings: return \"设置\"\n            case .diagnostics: return \"诊断\"\n            }\n        }\n    }\n\n    private let profileEditor: (Binding<String>, Bool) -> AnyView = { text, isEditable in\n        AnyView(ProfileEditorWrapperView(text: text, isEditable: isEditable))\n    }\n\n    var body: some View {\n        WithPerceptionTracking {\n            NavigationStackCompat {\n                VPSXHomeView(onConfigure: { presented = .configurations })\n                    .navigationTitle(\"SingBox\")\n                    .navigationBarTitleDisplayMode(.inline)\n                    .toolbar {\n                        ToolbarItem(placement: .topBarTrailing) {\n                            Menu {\n                                Button { presented = .configurations } label: {\n                                    Label(\"配置管理\", systemImage: \"doc.text\")\n                                }\n                                Button { presented = .logs } label: {\n                                    Label(\"日志\", systemImage: \"list.bullet.rectangle\")\n                                }\n                                Button { presented = .connections } label: {\n                                    Label(\"当前连接\", systemImage: \"list.bullet\")\n                                }\n                                Button { presented = .settings } label: {\n                                    Label(\"设置\", systemImage: \"gearshape\")\n                                }\n                            } label: {\n                                Image(systemName: \"ellipsis.circle\")\n                            }\n                        }\n                    }\n            }\n            .sheet(item: $presented) { destination in\n                NavigationStackCompat {\n                    destinationView(destination)\n                        .navigationTitle(destination.title)\n                        .navigationBarTitleDisplayMode(.inline)\n                        .toolbar {\n                            ToolbarItem(placement: .cancellationAction) {\n                                Button(\"完成\") { presented = nil }\n                            }\n                        }\n                        .onAppear { environments.connect() }\n                }\n                .tint(Color.accentColor)\n            }\n            .onAppear { environments.postReload() }\n            .onChangeCompat(of: scenePhase) { phase in\n                if phase == .active { environments.postReload() }\n            }\n            .onReceive(NotificationCenter.default.publisher(for: .reportReceived)) { _ in\n                Task {\n                    await environments.crashReportManager.refresh()\n                    await environments.oomReportManager.refresh()\n                    presented = .diagnostics\n                }\n            }\n            .onReceive(NotificationCenter.default.publisher(for: .navigateToSettingsPage)) { _ in\n                presented = .settings\n            }\n            .onReceive(environments.openSettings) { _ in presented = .settings }\n            .alert($alert)\n            .globalChecks()\n            .environment(\\.selection, $selection)\n            .environment(\\.importProfile, $importProfile)\n            .environment(\\.importRemoteProfile, $importRemoteProfile)\n            .environment(\\.profileEditor, profileEditor)\n            .handlesExternalEvents(preferring: [], allowing: [\"*\"])\n            .onOpenURL(perform: openURL)\n            .tint(Color.accentColor)\n        }\n    }\n\n    @ViewBuilder\n    private func destinationView(_ destination: Destination) -> some View {\n        switch destination {\n        case .configurations: MinimalSubscriptionsView()\n        case .logs: LogView()\n        case .connections: ConnectionListView()\n        case .settings: SettingView()\n        case .diagnostics: ToolsView()\n        }\n    }\n\n    private func openURL(url: URL) {\n        if url.host == \"import-remote-profile\" {\n            var error: NSError?\n            importRemoteProfile = LibboxParseRemoteProfileImportLink(url.absoluteString, &error)\n            if let error { alert = AlertState(action: \"parse remote profile import link\", error: error) }\n        } else if url.pathExtension == \"bpf\" {\n            do {\n                importProfile = try url.withSecurityScopedAccess {\n                    try .from(Data(contentsOf: url))\n                }\n            } catch {\n                alert = AlertState(action: \"import profile from URL\", error: error)\n            }\n        } else {\n            alert = AlertState(errorMessage: String(localized: \"Handled unknown URL \\(url.absoluteString)\"))\n        }\n    }\n}\n")
(root / "SFI/Application.swift").write_text("import ApplicationLibrary\nimport Foundation\nimport Library\nimport Perception\nimport SwiftUI\n\n@main\nstruct Application: App {\n    @UIApplicationDelegateAdaptor private var appDelegate: ApplicationDelegate\n    @StateModel private var environments = ExtensionEnvironments()\n\n    var body: some Scene {\n        WindowGroup {\n            MainView()\n                .tint(Color.accentColor)\n                .environmentModel(environments)\n        }\n    }\n}\n")
edit("ApplicationLibrary/Views/Setting/SettingView.swift", lambda s: "#if os(iOS)\n" + "import Foundation\nimport Libbox\nimport Library\nimport SwiftUI\n\npublic extension Notification.Name {\n    static let navigateToSettingsPage = Notification.Name(\"navigateToSettingsPage\")\n}\n\npublic enum SettingsPage: Hashable {\n    case app\n    case core, packetTunnel, onDemandRules, profileOverride, remoteControl, sponsors\n}\n\npublic struct SettingView: View {\n    public init() {}\n    public var body: some View {\n        FormView {\n            Section(\"常规设置\") {\n                FormNavigationLink { AppView() } label: {\n                    Label(\"应用与缓存\", systemImage: \"app.badge\")\n                }\n                FormNavigationLink { OnDemandRulesView() } label: {\n                    Label(\"按需连接\", systemImage: \"arrow.triangle.2.circlepath\")\n                }\n            }\n            Section(\"网络设置\") {\n                FormNavigationLink { PacketTunnelView() } label: {\n                    Label(\"VPN 网络\", systemImage: \"network\")\n                }\n                FormNavigationLink { ProfileOverrideView() } label: {\n                    Label(\"配置覆盖\", systemImage: \"slider.horizontal.3\")\n                }\n            }\n            Section(\"维护工具\") {\n                FormNavigationLink { CoreView() } label: {\n                    Label(\"内核与工作目录\", systemImage: \"shippingbox\")\n                }\n                FormNavigationLink { ToolsView() } label: {\n                    Label(\"网络诊断与报告\", systemImage: \"stethoscope\")\n                }\n            }\n            Section(\"关于\") {\n                FormTextItem(\"应用版本\", Bundle.main.object(forInfoDictionaryKey: \"CFBundleShortVersionString\") as? String ?? \"—\")\n                FormTextItem(\"构建号\", Bundle.main.object(forInfoDictionaryKey: \"CFBundleVersion\") as? String ?? \"—\")\n                FormTextItem(\"内核版本\", LibboxVersion())\n                FormLink(destination: URL(string: \"https://sing-box.sagernet.org/\")!) {\n                    Label(\"官方文档\", systemImage: \"doc.text\")\n                }\n                FormLink(destination: URL(string: \"https://github.com/SagerNet/sing-box\")!) {\n                    Label(\"开源源码与许可证\", systemImage: \"chevron.left.forwardslash.chevron.right\")\n                }\n            }\n        }\n        .tint(Color.accentColor)\n    }\n}\n" + "\n#else\n" + s + "\n#endif\n")
edit("ApplicationLibrary/Views/Tools/ToolsView.swift", lambda s: "#if os(iOS)\nimport Library\nimport Perception\nimport SwiftUI\n\n@MainActor\npublic struct ToolsView: View {\n    @EnvironmentModel private var environments: ExtensionEnvironments\n    public init() {}\n\n    public var body: some View {\n        WithPerceptionTracking {\n            FormView {\n                Section(\"网络诊断\") {\n                    FormNavigationLink { NetworkQualityView() } label: {\n                        Label(\"网络质量\", systemImage: \"network\")\n                    }\n                    FormNavigationLink { STUNTestView() } label: {\n                        Label(\"STUN 测试\", systemImage: \"arrow.triangle.swap\")\n                    }\n                }\n                Section(\"诊断报告\") {\n                    FormNavigationLink { CrashReportListView() } label: {\n                        Label(\"崩溃报告\", systemImage: \"ladybug.fill\")\n                            .badge(environments.crashReportManager.unreadCount)\n                    }\n                    FormNavigationLink { OOMReportListView() } label: {\n                        Label(\"内存报告\", systemImage: \"memorychip\")\n                            .badge(environments.oomReportManager.unreadCount)\n                    }\n                    FormNavigationLink { PowerReportListView() } label: {\n                        Label(\"功耗报告\", systemImage: \"battery.50percent\")\n                            .badge(environments.powerReportManager.unreadCount)\n                    }\n                }\n            }\n        }\n    }\n}\n#endif\n" + "\n#if !os(iOS)\n" + s + "\n#endif\n")
edit("ApplicationLibrary/Views/Setting/MacAppView.swift", lambda s: one(s, "                        #if !os(tvOS)\n                            Section(\"Tailscale\") {\n                                FormNavigationLink {\n                                    GhosttyConfigurationView()\n                                } label: {\n                                    Text(\"Ghostty Configuration\")\n                                }\n                            }\n                        #endif\n", ""))
(root / "ApplicationLibrary/Views/Setting/ProfileOverrideView.swift").write_text("import Library\nimport Perception\nimport SwiftUI\n\npublic struct ProfileOverrideView: View {\n    @EnvironmentModel private var environments: ExtensionEnvironments\n    @State private var isLoading = true\n    @State private var alert: AlertState?\n    @State private var autoRouteUseSubRangesByDefault = false\n    @State private var excludeAPNsRoute = false\n\n    public init() {}\n    public var body: some View {\n        Group {\n            if isLoading {\n                ProgressView().onAppear {\n                    Task {\n                        await loadSettings()\n                    }\n                }\n            } else {\n                FormView {\n                    FormToggle(\"No Default Route\", \"\"\"\n                    By default, segment routing is used in `auto_route` instead of global routing.\n                    If `<route_address/route_exclude_address>` exists in the configuration, this item will not take effect on the corresponding network (commonly used to resolve HomeKit compatibility issues).\n                    On macOS, enabling this option will cause Internet Sharing to not work properly.\n                    \"\"\", $autoRouteUseSubRangesByDefault) { newValue in\n                        await SharedPreferences.autoRouteUseSubRangesByDefault.set(newValue)\n                        await reloadService()\n                    }\n\n                    FormToggle(\"Exclude APNs Route\", \"Append `push.apple.com` to `bypass_domain`, and `17.0.0.0/8` to `route_exclude_address`.\", $excludeAPNsRoute) { newValue in\n                        await SharedPreferences.excludeAPNsRoute.set(newValue)\n                        await reloadService()\n                    }\n\n                    FormButton {\n                        Task {\n                            await SharedPreferences.resetProfileOverride()\n                            await reloadService()\n                            isLoading = true\n                        }\n                    } label: {\n                        Label(\"Reset\", systemImage: \"eraser.fill\")\n                    }\n                    .foregroundColor(.red)\n                }\n            }\n        }\n        .navigationTitle(\"Profile Override\")\n        .alert($alert)\n        #if os(iOS)\n            .navigationBarTitleDisplayMode(.inline)\n        #endif\n    }\n\n    private func reloadService() async {\n        guard let profile = environments.extensionProfile, profile.status.isConnected else {\n            return\n        }\n        do {\n            try await profile.reloadService()\n        } catch {\n            alert = AlertState(action: \"reload service\", error: error)\n        }\n    }\n\n    @MainActor\n    private func loadSettings() async {\n        autoRouteUseSubRangesByDefault = await SharedPreferences.autoRouteUseSubRangesByDefault.get()\n        excludeAPNsRoute = await SharedPreferences.excludeAPNsRoute.get()\n        isLoading = false\n    }\n}\n")
(root / "SFI/GhosttyConfigEditorWrapperView.swift").unlink()
print("VPSX_CLIENT_PRUNE_STAGE1: removed legacy SFI navigation, terminal startup, ghostty editor wrapper and unused iOS settings/tool UI")

# Run the separately maintained stage-2 pruning on the prepared checkout.
exec(compile(Path("scripts/prune-ios-client.py").read_text(), "scripts/prune-ios-client.py", "exec"))

exec(compile(Path("scripts/prune-legacy-ui.py").read_text(), "scripts/prune-legacy-ui.py", "exec"))

# Fix first-attempt import lifecycle, retaining the copy picker and upstream
# validation. A selected JSON file changes the form directly, not through a
# second SwiftUI dismissal callback that can race the document-picker delegate.
edit("ApplicationLibrary/Views/Profile/NewProfileMenuView.swift", lambda s: one(s, """                    copiedFileResult = result
                    showFileImporter = false
""", """                    if let result, case let .success(file) = result,
                       file.url.pathExtension.lowercased() != "bpf" {
                        copiedFileResult = nil
                        showFileImporter = false
                        handleCopiedFile(result)
                    } else {
                        copiedFileResult = result
                        showFileImporter = false
                    }
"""))
# A picker on the creation form only updates inline fields, so do it directly.
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """                .sheet(isPresented: $viewModel.pickerPresented, onDismiss: {
                    guard let result = copiedFileResult else { return }
                    copiedFileResult = nil
                    do {
                        let file = try result.get()
                        guard let text = String(data: file.data, encoding: .utf8) else {
                            throw CocoaError(.fileReadInapplicableStringEncoding)
                        }
                        viewModel.fileURL = file.url
                        viewModel.fileContent = text
                    } catch {
                        viewModel.fileURL = nil
                        viewModel.fileContent = nil
                        viewModel.alert = AlertState(action: "read imported profile file", error: error)
                    }
                }) {
                    VPSXCopyPicker(contentTypes: [.json, .data], onResult: { result in
                        copiedFileResult = result
                        viewModel.pickerPresented = false
                    })
                }
""", """                .sheet(isPresented: $viewModel.pickerPresented) {
                    VPSXCopyPicker(contentTypes: [.json, .data], onResult: { result in
                        viewModel.pickerPresented = false
                        guard let result else { return }
                        do {
                            let file = try result.get()
                            guard let text = String(data: file.data, encoding: .utf8) else {
                                throw CocoaError(.fileReadInapplicableStringEncoding)
                            }
                            viewModel.fileURL = file.url
                            viewModel.fileContent = text
                        } catch {
                            viewModel.fileURL = nil
                            viewModel.fileContent = nil
                            viewModel.alert = AlertState(action: "read imported profile file", error: error)
                        }
                    })
                }
"""))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """    #if os(iOS)
    @State private var copiedFileResult: Result<VPSXCopiedProfileFile, Error>?
    #endif
""", ""))
# Exactly one completion owner: the parent closes its creation sheet when
# onSuccess is supplied, otherwise the view model uses the native DismissAction.
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """        #if os(tvOS)
            onSuccess == nil
        #else
            true
        #endif
""", """        onSuccess == nil
"""))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """                .onChangeCompat(of: viewModel.createSucceeded) { newValue in
                    if newValue, ownsDismiss {
                        dismiss()
                    }
                }
""", ""))
# Guard the delegate from sending duplicate selection/cancel events.
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """        let onResult: (Result<VPSXCopiedProfileFile, Error>?) -> Void

        init(onResult:""", """        let onResult: (Result<VPSXCopiedProfileFile, Error>?) -> Void
        private var delivered = false

        private func deliver(_ result: Result<VPSXCopiedProfileFile, Error>?) {
            guard !delivered else { return }
            delivered = true
            onResult(result)
        }

        init(onResult:"""))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """                onResult(nil)
                return
""", """                deliver(nil)
                return
"""))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """                onResult(.success(VPSXCopiedProfileFile(url: url, data: data)))
            } catch {
                onResult(.failure(error))
""", """                deliver(.success(VPSXCopiedProfileFile(url: url, data: data)))
            } catch {
                deliver(.failure(error))
"""))
edit("ApplicationLibrary/Views/Profile/NewProfileView.swift", lambda s: one(s, """        func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
            onResult(nil)
""", """        func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
            deliver(nil)
"""))
print("VPSX_IMPORT_LIFECYCLE_APPLIED")
