import AppIntents

/// The widget extension compiles this type for its button, but `perform` runs in the app.
@MainActor
enum IntentBridge {
    static var sync: (() async throws -> Void)?
}

/// `LiveActivityIntent` lets the system start the Live Activity without opening the app, so a
/// "When CarPlay connects" automation in Shortcuts can run it hands-free. `AudioPlaybackIntent`
/// asks for permission to start the background audio that keeps the app following.
struct SyncNowPlayingIntent: LiveActivityIntent, AudioPlaybackIntent {
    static let title: LocalizedStringResource = "Sync Now Playing"
    static let description = IntentDescription(
        "Checks what Spotify is playing and shows it as a Live Activity, including on the CarPlay Dashboard.")

    func perform() async throws -> some IntentResult {
        try await IntentBridge.sync?()
        return .result()
    }
}
