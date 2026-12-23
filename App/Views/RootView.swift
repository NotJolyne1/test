import LyricsCore
import SwiftUI

struct RootView: View {
    @Environment(NowPlayingSession.self) private var session
    @State private var showsSettings = false
    let cache: CacheManager

    var body: some View {
        @Bindable var session = session
        NavigationStack {
            Group {
                if session.isConnected { NowPlayingView() } else { ConnectView() }
            }
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Settings", systemImage: "gearshape") { showsSettings = true }
                }
            }
        }
        .sheet(isPresented: $showsSettings) { SettingsView(cache: cache) }
        .alert("Something Went Wrong", isPresented: Binding(
            get: { session.alert != nil }, set: { if !$0 { session.alert = nil } })) {
                Button("OK") {}
            } message: {
                Text(session.alert ?? "")
            }
    }
}

struct ConnectView: View {
    @Environment(NowPlayingSession.self) private var session
    @Environment(SettingsManager.self) private var settings
    @State private var isConnecting = false

    var body: some View {
        @Bindable var settings = settings
        Form {
            Section {
                VStack(spacing: 12) {
                    Image(systemName: "quote.bubble.fill").font(.system(size: 52)).foregroundStyle(.tint)
                    Text("Lyrics That Follow Spotify").font(.title2.bold())
                    Text("Play something in Spotify and the words keep up on their own.")
                        .foregroundStyle(.secondary)
                }
                .multilineTextAlignment(.center)
                .frame(maxWidth: .infinity)
                .padding(.vertical)
            }
            .listRowBackground(Color.clear)

            Section {
                TextField("Client ID", text: $settings.clientID)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .font(.body.monospaced())
                LabeledContent("Redirect URI") {
                    Text(SpotifyAuthentication.redirectURI).textSelection(.enabled)
                }
                .font(.footnote)
                Link("Open Spotify Dashboard", destination: URL(string: "https://developer.spotify.com/dashboard")!)
            } header: {
                Text("Your Spotify App")
            } footer: {
                Text("Create an app in the dashboard, add the redirect URI exactly as shown, then paste its Client ID.")
            }

            Section {
                Button {
                    isConnecting = true
                    Task {
                        await session.connect()
                        isConnecting = false
                    }
                } label: {
                    Text(isConnecting ? "Connecting…" : "Connect Spotify").frame(maxWidth: .infinity).bold()
                }
                .disabled(isConnecting || settings.clientID.trimmingCharacters(in: .whitespaces).isEmpty)
            } footer: {
                if let problem = session.playbackProblem { Text(problem).foregroundStyle(.red) }
            }
        }
        .navigationTitle("LyricLane")
        .navigationBarTitleDisplayMode(.inline)
    }
}
