import LyricsCore
import SwiftUI

enum HighlightColor: String, CaseIterable, Identifiable {
    case white, green, orange, pink, blue
    var id: Self { self }
    var name: String { self == .white ? "Default" : rawValue.capitalized }
    var color: Color {
        switch self {
        case .white: .primary
        case .green: .green
        case .orange: .orange
        case .pink: .pink
        case .blue: .blue
        }
    }
}

@MainActor @Observable
final class SettingsManager {
    @ObservationIgnored private let defaults: UserDefaults
    @ObservationIgnored private let keychain: KeychainStore
    private static let musixmatchAccount = "musixmatch-key"

    /// A client ID is a public identifier under PKCE, not a secret.
    var clientID: String { didSet { defaults.set(clientID, forKey: "clientID") } }
    /// Seconds. Positive shows lyrics sooner.
    var lyricOffset: Double { didSet { defaults.set(lyricOffset, forKey: "lyricOffset") } }
    var fontSize: Double { didSet { defaults.set(fontSize, forKey: "fontSize") } }
    var highlight: HighlightColor { didSet { defaults.set(highlight.rawValue, forKey: "highlight") } }
    var prefersWordTiming: Bool { didSet { defaults.set(prefersWordTiming, forKey: "prefersWordTiming") } }
    var usesLRCLIB: Bool { didSet { defaults.set(usesLRCLIB, forKey: "usesLRCLIB") } }
    var keepsScreenOn: Bool { didSet { defaults.set(keepsScreenOn, forKey: "keepsScreenOn") } }
    var showsLiveActivity: Bool { didSet { defaults.set(showsLiveActivity, forKey: "showsLiveActivity") } }
    var showsLyricsInCar: Bool { didSet { defaults.set(showsLyricsInCar, forKey: "showsLyricsInCar") } }
    var followsWhenLocked: Bool { didSet { defaults.set(followsWhenLocked, forKey: "followsWhenLocked") } }
    private(set) var musixmatchKey: String

    init(defaults: UserDefaults = .standard, keychain: KeychainStore = KeychainStore()) {
        self.defaults = defaults
        self.keychain = keychain
        if !defaults.bool(forKey: "hasLaunched") {
            // Keychain items outlive an uninstall. A fresh install should start signed out.
            try? KeychainTokenStorage(keychain: keychain).delete()
            try? keychain.delete(Self.musixmatchAccount)
            defaults.set(true, forKey: "hasLaunched")
        }
        defaults.register(defaults: [
            "fontSize": 28.0, "prefersWordTiming": true, "usesLRCLIB": true,
            "keepsScreenOn": true, "showsLiveActivity": true,
            "showsLyricsInCar": true, "followsWhenLocked": true,
        ])
        clientID = defaults.string(forKey: "clientID") ?? ""
        lyricOffset = defaults.double(forKey: "lyricOffset")
        fontSize = defaults.double(forKey: "fontSize")
        highlight = HighlightColor(rawValue: defaults.string(forKey: "highlight") ?? "") ?? .white
        prefersWordTiming = defaults.bool(forKey: "prefersWordTiming")
        usesLRCLIB = defaults.bool(forKey: "usesLRCLIB")
        keepsScreenOn = defaults.bool(forKey: "keepsScreenOn")
        showsLiveActivity = defaults.bool(forKey: "showsLiveActivity")
        showsLyricsInCar = defaults.bool(forKey: "showsLyricsInCar")
        followsWhenLocked = defaults.bool(forKey: "followsWhenLocked")
        let stored = try? keychain.data(Self.musixmatchAccount)
        musixmatchKey = stored.map { String(decoding: $0, as: UTF8.self) } ?? ""
    }

    func setMusixmatchKey(_ key: String) throws {
        let key = key.trimmingCharacters(in: .whitespacesAndNewlines)
        if key.isEmpty {
            try keychain.delete(Self.musixmatchAccount)
        } else {
            try keychain.set(Data(key.utf8), Self.musixmatchAccount)
        }
        musixmatchKey = key
    }

    /// Musixmatch goes first when configured because only it reliably has word timing.
    func makeProviders(http: HTTPClient) -> [any LyricsProvider] {
        var providers: [any LyricsProvider] = []
        if !musixmatchKey.isEmpty { providers.append(MusixmatchProvider(http: http, apiKey: musixmatchKey)) }
        if usesLRCLIB { providers.append(LRCLIBProvider(http: http, userAgent: "LyricLane/1.0 (iOS)")) }
        return providers
    }
}
