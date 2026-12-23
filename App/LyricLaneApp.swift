import AppIntents
import LyricsCore
import SwiftUI

/// Builds the object graph once per process, including background launches.
@MainActor
final class AppServices {
    static let shared = AppServices()

    let cache: CacheManager
    let session: NowPlayingSession

    private init() {
        let direct = URLSessionHTTPClient()
        let retrying = RetryingHTTPClient(base: direct)
        cache = CacheManager(directory: URL.cachesDirectory.appending(path: "Lyrics"))
        let settings = SettingsManager()
        let tokens = SpotifyTokenManager(http: direct, storage: KeychainTokenStorage())
        session = NowPlayingSession(
            settings: settings, carPlay: CarPlayManager(), tokens: tokens,
            spotify: SpotifyManager(http: direct, tokens: tokens),
            lyrics: LyricsManager(cache: cache), lyricsHTTP: retrying,
            liveActivity: LiveActivityManager(), background: BackgroundManager())
    }
}

@main
struct LyricLaneApp: App {
    @Environment(\.scenePhase) private var phase
    private let services = AppServices.shared

    init() {
        IntentBridge.sync = { try await AppServices.shared.session.syncFromIntent() }
    }

    var body: some Scene {
        WindowGroup {
            RootView(cache: services.cache)
                .environment(services.session)
                .environment(services.session.settings)
                .environment(services.session.carPlay)
        }
        .onChange(of: phase, initial: true) { _, phase in
            switch phase {
            case .active: Task { await services.session.enterForeground() }
            case .background: services.session.enterBackground()
            default: break
            }
        }
        .backgroundTask(.appRefresh(BackgroundManager.refreshIdentifier)) {
            await AppServices.shared.session.backgroundRefresh()
        }
    }
}

struct LyricLaneShortcuts: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(intent: SyncNowPlayingIntent(), phrases: ["Sync \(.applicationName)"],
                    shortTitle: "Sync Now Playing", systemImageName: "music.note")
    }
}
