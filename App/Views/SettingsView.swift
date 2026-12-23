import LyricsCore
import SwiftUI

struct SettingsView: View {
    @Environment(NowPlayingSession.self) private var session
    @Environment(SettingsManager.self) private var settings
    @Environment(CarPlayManager.self) private var carPlay
    @Environment(\.dismiss) private var dismiss
    @State private var usage: CacheManager.Usage?
    @State private var musixmatchKey = ""
    let cache: CacheManager

    var body: some View {
        @Bindable var settings = settings
        NavigationStack {
            Form {
                Section("Spotify") {
                    LabeledContent("Status", value: session.isConnected ? "Connected" : "Not connected")
                    if session.isConnected {
                        Button("Disconnect", role: .destructive) { Task { await session.disconnect() } }
                    }
                }

                Section {
                    LabeledContent("Status", value: carPlay.isConnected ? "Connected" : "Not connected")
                    Toggle("Live Activity", isOn: $settings.showsLiveActivity)
                    Toggle("Lyrics on CarPlay", isOn: $settings.showsLyricsInCar)
                        .disabled(!settings.showsLiveActivity)
                    Toggle("Keep Following When Locked", isOn: $settings.followsWhenLocked)
                    Toggle("Keep Screen On While Playing", isOn: $settings.keepsScreenOn)
                } header: {
                    Text("CarPlay")
                } footer: {
                    Text("On iOS 26 or later the Live Activity appears on the CarPlay Dashboard. Lyrics there are meant for passengers. Keep your eyes on the road. Following while locked uses more battery and stops ten minutes after the music does.")
                }

                Section {
                    VStack(alignment: .leading) {
                        LabeledContent("Offset", value: offsetLabel)
                        Slider(value: $settings.lyricOffset, in: -3...3, step: 0.1) { Text("Offset") }
                    }
                    Toggle("Prefer Word-by-Word", isOn: $settings.prefersWordTiming)
                } header: {
                    Text("Sync")
                } footer: {
                    Text("Move right if lyrics appear late, left if they appear early. Wireless audio delay usually makes them early.")
                }

                Section {
                    Toggle("LRCLIB", isOn: $settings.usesLRCLIB)
                    SecureField("Musixmatch API Key", text: $musixmatchKey)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                        .onSubmit(saveKey)
                    if musixmatchKey != settings.musixmatchKey { Button("Save Key", action: saveKey) }
                } header: {
                    Text("Lyrics Sources")
                } footer: {
                    Text("LRCLIB is free and needs no key. Musixmatch needs your own key, and its plan decides whether timed lyrics are included.")
                }

                Section("Appearance") {
                    VStack(alignment: .leading) {
                        LabeledContent("Text Size", value: "\(Int(settings.fontSize))")
                        Slider(value: $settings.fontSize, in: 18...44, step: 1) { Text("Text Size") }
                    }
                    Picker("Highlight", selection: $settings.highlight) {
                        ForEach(HighlightColor.allCases) { Text($0.name).tag($0) }
                    }
                }

                Section("Storage") {
                    LabeledContent("Saved Lyrics", value: usageLabel)
                    Button("Clear Saved Lyrics", role: .destructive) {
                        Task {
                            await session.clearLyricsCache()
                            usage = await cache.usage()
                        }
                    }
                }

                Section { NavigationLink("Diagnostics") { DiagnosticsView() } }
            }
            .navigationTitle("Settings")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } } }
            .task {
                musixmatchKey = settings.musixmatchKey
                usage = await cache.usage()
            }
            .onChange(of: settings.lyricOffset) { session.restartTicking() }
            .onChange(of: settings.showsLiveActivity) { session.liveActivitySettingChanged() }
            .onChange(of: settings.showsLyricsInCar) { session.liveActivitySettingChanged() }
            .onChange(of: settings.followsWhenLocked) { session.updateBackgroundAudio() }
            .onChange(of: settings.usesLRCLIB) { applyProviders() }
            .onChange(of: settings.prefersWordTiming) { applyProviders() }
        }
    }

    private var offsetLabel: String {
        let offset = settings.lyricOffset
        if abs(offset) < 0.05 { return "None" }
        return "\(abs(offset).formatted(.number.precision(.fractionLength(1)))) s \(offset > 0 ? "sooner" : "later")"
    }

    private var usageLabel: String {
        guard let usage else { return "" }
        let size = Int64(usage.bytes).formatted(.byteCount(style: .file))
        return "\(usage.files) \(usage.files == 1 ? "song" : "songs"), \(size)"
    }

    private func saveKey() {
        do {
            try settings.setMusixmatchKey(musixmatchKey)
            musixmatchKey = settings.musixmatchKey
            applyProviders()
        } catch {
            session.alert = error.localizedDescription
            dismiss() // The alert belongs to the screen underneath.
        }
    }

    private func applyProviders() { Task { await session.applyProviderSettings() } }
}

private struct DiagnosticsView: View {
    @State private var log = ""
    @State private var isLoading = true

    var body: some View {
        ScrollView {
            Text(log.isEmpty && !isLoading ? "No events since launch." : log)
                .font(.caption.monospaced())
                .textSelection(.enabled)
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding()
        }
        .overlay { if isLoading { ProgressView() } }
        .navigationTitle("Diagnostics")
        .toolbar { if !log.isEmpty { ShareLink(item: log) } }
        .task {
            do { log = try await AppLog.export() } catch { log = error.localizedDescription }
            isLoading = false
        }
    }
}
