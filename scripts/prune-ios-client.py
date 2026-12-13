# Stage 2: remove unwanted iOS client code from the archive build.
from pathlib import Path
import re

root = Path("sing-box-for-apple")

def one(s, old, new):
    if s.count(old) != 1:
        raise RuntimeError("Unexpected prune anchor: " + old[:120])
    return s.replace(old, new, 1)

# Preserve upstream source on non-iOS platforms, but exclude these implementation
# bodies from the SFI compilation. This checkout is used only for SFI archives.
excluded = ["ApplicationLibrary/Views/Setting/EditGhosttyConfigView.swift","ApplicationLibrary/Views/Setting/FontPickerView.swift","ApplicationLibrary/Views/Setting/GhosttyConfigEditorEnvironment.swift","ApplicationLibrary/Views/Setting/GhosttyConfigurationView.swift","ApplicationLibrary/Views/SidebarView.swift","ApplicationLibrary/Views/Terminal/TailsshTerminalExtras.swift","ApplicationLibrary/Views/Terminal/TailsshTerminalSurfaceView.swift","ApplicationLibrary/Views/Terminal/TerminalCommands.swift","ApplicationLibrary/Views/Terminal/TerminalPresentation.swift","ApplicationLibrary/Views/Terminal/TerminalSessionContainerView.swift","ApplicationLibrary/Views/Terminal/TerminalSessionContentView.swift","ApplicationLibrary/Views/Terminal/TerminalSessionManager.swift","ApplicationLibrary/Views/Terminal/TerminalSessionMenuButton.swift","ApplicationLibrary/Views/Terminal/TerminalWrapperView.swift","ApplicationLibrary/Views/Terminal/TerminalWrapperViewModel.swift","ApplicationLibrary/Views/Terminal/ThemePickerView.swift","ApplicationLibrary/Views/Tools/TaildropInboxViewModel.swift","ApplicationLibrary/Views/Tools/TaildropSendManager.swift","ApplicationLibrary/Views/Tools/TaildropView.swift","ApplicationLibrary/Views/Tools/TailscaleEndpointView.swift","ApplicationLibrary/Views/Tools/TailscaleExitNodePickerView.swift","ApplicationLibrary/Views/Tools/TailscalePeerView.swift","ApplicationLibrary/Views/Tools/TailscalePingViewModel.swift","ApplicationLibrary/Views/Tools/TailscaleSSHPeerStore.swift","ApplicationLibrary/Views/Tools/TailscaleSSHPromptView.swift","ApplicationLibrary/Views/Tools/TailscaleStatusSubscription.swift","ApplicationLibrary/Views/Tools/TailscaleStatusViewModel.swift","Library/Shared/ImportedFontStore.swift"]
for relative in excluded:
    path = root / relative
    original = path.read_text()
    path.write_text("#if !os(iOS)\n" + original + "\n#endif\n")

# Log filtering/export remains native. Remove remote server discovery and controls.
log_path = root / "ApplicationLibrary/Views/Log/LogView.swift"
log = log_path.read_text()
for old, new in [["    #if os(iOS)\n        @State private var remoteServers: [RemoteServer] = []\n        @Environment(\\.remoteControlInToolbar) private var remoteControlInToolbar\n    #endif\n",""],["                #if os(iOS)\n                    .onAppear {\n                        Task { await reloadRemoteServers() }\n                    }\n                    .onReceive(NotificationCenter.default.publisher(for: .remoteServersUpdated)) { _ in\n                        Task { await reloadRemoteServers() }\n                    }\n                #endif\n",""],["                        remoteServers: remoteControlInToolbar ? [] : remoteServers,\n                        activeRemoteServerID: environments.remoteServer?.id,\n                        onSelectLocalDevice: { environments.exitRemoteControl() },\n                        onSelectRemoteServer: { server in\n                            guard environments.remoteServer?.id != server.id else { return }\n                            environments.enterRemoteControl(server)\n                        }\n",""],["selectedLogLevel: viewModel.selectedLogLevel,\n                    ))","selectedLogLevel: viewModel.selectedLogLevel\n                    ))"],["LogMenuView(viewModel: viewModel, remoteServers: remoteServers)","LogMenuView(viewModel: viewModel)"],["        #if os(iOS)\n            private func reloadRemoteServers() async {\n                remoteServers = await (try? RemoteServerManager.list()) ?? []\n            }\n        #endif\n",""],["            let remoteServers: [RemoteServer]\n            let activeRemoteServerID: Int64?\n            let onSelectLocalDevice: () -> Void\n            let onSelectRemoteServer: (RemoteServer) -> Void\n",""],["        var remoteServers: [RemoteServer] = []\n",""],["                    RemoteControlMenuItems(servers: remoteServers)\n",""]]:
    log = one(log, old, new)
start = log.index("                var children: [UIMenuElement] = [logLevelMenu, saveMenu, clearAction]")
end = log.index("                return UIMenu(children: children)", start)
log = log[:start] + "                let children: [UIMenuElement] = [logLevelMenu, saveMenu, clearAction]\n" + log[end:]
log_path.write_text(log)

# The generated project is iOS-only: remove Ghostty products and their package
# from the project itself instead of relying on dead-code stripping.
project_path = root / "sing-box.xcodeproj/project.pbxproj"
project = project_path.read_text()
ghostty_ids = ["3AE8490F2FC559980016E814","3AE849112FC559A30016E814","3AE8490E2FC559980016E814","3AE849102FC559A30016E814","3AC6CFCF2FC07CA200F5B0AE"]
for ident in ghostty_ids:
    # PBX object definitions can be one line or a tab-indented multiline block.
    pattern = r"(?m)^\t\t" + ident + r" /\*[^*\n]*\*/ = \{(?:[^\n]*\};\n|\n[\s\S]*?^\t\t\};\n)"
    project, n = re.subn(pattern, "", project)
    if n != 1:
        raise RuntimeError("Ghostty object not found exactly once: " + ident)
    project = re.sub(r"(?m)^\t+" + ident + r" /\*[^*\n]*\*/,\n", "", project)
for ident in ghostty_ids:
    if ident in project:
        raise RuntimeError("Ghostty reference still present: " + ident)
if "libghostty-spm" in project or "GhosttyTerminal" in project or "GhosttyTheme" in project:
    raise RuntimeError("Ghostty package still present")

# Taildrop share/action extensions are separate from the VPN packet tunnel and
# file-provider import extension. Remove only their SFI embedding/dependency rows.
for ident in ["3AF7B00D2FF10001000A0001","3AF7B10D2FF10002000A0001","3AF7B0102FF10001000A0001","3AF7B1102FF10002000A0001"]:
    project, n = re.subn(r"(?m)^\t+" + ident + r" /\*[^*\n]*\*/,\n", "", project)
    if n != 1:
        raise RuntimeError("SFI extension reference not found exactly once: " + ident)
project_path.write_text(project)

print("VPSX_PRUNE_STAGE2_OK: excluded", len(excluded), "client Swift files from iOS, removed Ghostty package and detached Taildrop share/action extensions")
