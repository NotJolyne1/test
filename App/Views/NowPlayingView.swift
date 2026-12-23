import LyricsCore
import SwiftUI

struct NowPlayingView: View {
    @Environment(NowPlayingSession.self) private var session
    @Environment(CarPlayManager.self) private var carPlay

    var body: some View {
        VStack(spacing: 0) {
            if let problem = session.playbackProblem {
                Banner(text: problem, symbol: "exclamationmark.triangle.fill", tint: .orange)
            }
            if carPlay.isConnected {
                Banner(text: "CarPlay connected. Lyrics here are for passengers.", symbol: "car.fill", tint: .blue)
            }
            LyricsArea().frame(maxHeight: .infinity)
            if session.content != nil { PlayerBar() }
        }
        .navigationTitle("Now Playing")
        .navigationBarTitleDisplayMode(.inline)
    }
}

private struct Banner: View {
    let text: String
    let symbol: String
    let tint: Color

    var body: some View {
        Label(text, systemImage: symbol)
            .font(.footnote)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal)
            .padding(.vertical, 8)
            .background(tint.opacity(0.15))
    }
}

private struct LyricsArea: View {
    @Environment(NowPlayingSession.self) private var session

    var body: some View {
        switch session.content {
        case nil:
            ContentUnavailableView("Nothing Playing", systemImage: "music.note",
                                   description: Text("Start a song in Spotify."))
        case .advertisement?:
            ContentUnavailableView("Advertisement", systemImage: "megaphone",
                                   description: Text("Lyrics return with the next song."))
        case .episode(let title)?:
            ContentUnavailableView(title, systemImage: "mic", description: Text("Podcasts have no lyrics."))
        case .unknown?:
            ContentUnavailableView("Not Recognized", systemImage: "questionmark.circle",
                                   description: Text("Spotify did not say what is playing."))
        case .track?:
            trackLyrics
        }
    }

    @ViewBuilder private var trackLyrics: some View {
        switch session.lyricsState {
        case .idle, .loading:
            ProgressView("Finding lyrics")
        case .loaded(let lyrics):
            switch lyrics.body {
            case .synced: SyncedLyricsView(lyrics: lyrics)
            case .plain(let text): PlainLyricsView(text: text, lyrics: lyrics)
            case .instrumental:
                ContentUnavailableView("Instrumental", systemImage: "pianokeys",
                                       description: Text("This track has no words."))
            }
        case .unavailable:
            ContentUnavailableView {
                Label("No Lyrics Found", systemImage: "text.badge.xmark")
            } description: {
                Text("None of your lyrics sources has this recording.")
            } actions: {
                Button("Search Again") { session.reloadLyrics() }
            }
        case .noProviders:
            ContentUnavailableView("No Lyrics Sources", systemImage: "text.badge.xmark",
                                   description: Text("Turn one on in Settings."))
        case .failed(let message):
            ContentUnavailableView {
                Label("Couldn’t Load Lyrics", systemImage: "wifi.exclamationmark")
            } description: {
                Text("\(message) Retrying automatically.")
            } actions: {
                Button("Try Now") { session.reloadLyrics() }
            }
        }
    }
}

private struct SyncedLyricsView: View {
    @Environment(NowPlayingSession.self) private var session
    @Environment(SettingsManager.self) private var settings
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @ScaledMetric(relativeTo: .title) private var textScale = 1.0
    let lyrics: Lyrics

    var body: some View {
        ScrollViewReader { proxy in
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    ForEach(Array(lyrics.lines.enumerated()), id: \.offset) { index, line in
                        text(line, at: index)
                            .font(.system(size: settings.fontSize * textScale, weight: .bold))
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .accessibilityAddTraits(index == session.cursor.line ? .isSelected : [])
                            .id(index)
                    }
                    SourceNote(lyrics: lyrics)
                }
                .padding(.horizontal, 24)
                .padding(.vertical, 160)
            }
            .scrollIndicators(.hidden)
            .onChange(of: session.cursor.line, initial: true) { _, line in
                withAnimation(reduceMotion ? nil : .smooth(duration: 0.35)) {
                    proxy.scrollTo(line ?? 0, anchor: .center)
                }
            }
        }
    }

    private func text(_ line: LyricLine, at index: Int) -> Text {
        let active = settings.highlight.color
        guard index == session.cursor.line else {
            return Text(line.text.isEmpty ? "♪" : line.text).foregroundStyle(.tertiary)
        }
        guard !line.words.isEmpty else {
            return Text(line.text.isEmpty ? "♪" : line.text).foregroundStyle(active)
        }
        let sung = line.words.prefix((session.cursor.word ?? -1) + 1).map(\.text).joined()
        let rest = line.words.dropFirst((session.cursor.word ?? -1) + 1).map(\.text).joined()
        return Text(sung).foregroundStyle(active) + Text(rest).foregroundStyle(.secondary)
    }
}

private struct PlainLyricsView: View {
    let text: String
    let lyrics: Lyrics

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Label("Only untimed lyrics are available, so they can’t scroll with the song.",
                      systemImage: "clock.badge.xmark")
                    .font(.footnote).foregroundStyle(.secondary)
                Text(text).font(.title3).textSelection(.enabled)
                SourceNote(lyrics: lyrics)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(24)
        }
    }
}

private struct SourceNote: View {
    let lyrics: Lyrics

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("Lyrics from \(lyrics.providerID)")
            if let copyright = lyrics.copyright { Text(copyright) }
        }
        .font(.caption)
        .foregroundStyle(.secondary)
        .padding(.top)
    }
}

private struct PlayerBar: View {
    @Environment(NowPlayingSession.self) private var session

    var body: some View {
        VStack(spacing: 12) {
            if let track = session.content?.track {
                HStack {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(track.title).font(.headline).lineLimit(1)
                        Text(track.artistLine).font(.subheadline).foregroundStyle(.secondary).lineLimit(1)
                    }
                    Spacer()
                    if let url = track.url {
                        Link(destination: url) { Label("Open in Spotify", systemImage: "arrow.up.forward.app") }
                            .labelStyle(.iconOnly)
                    }
                }
                TimelineView(.animation(minimumInterval: 0.5, paused: !session.clock.isRunning)) { _ in
                    progress(track, position: session.clock.position(at: MonotonicTime.now()))
                }
            }
            HStack(spacing: 44) {
                control("Previous", "backward.fill", .previous)
                if session.isPlaying {
                    control("Pause", "pause.fill", .pause).font(.largeTitle)
                } else {
                    control("Play", "play.fill", .play).font(.largeTitle)
                }
                control("Next", "forward.fill", .next)
            }
            .font(.title2)
            .buttonStyle(.plain)
            if let device = session.deviceName {
                Label(device, systemImage: "hifispeaker").font(.caption).foregroundStyle(.secondary)
            }
        }
        .padding()
        .background(.bar)
    }

    private func progress(_ track: Track, position: TimeInterval) -> some View {
        VStack(spacing: 4) {
            ProgressView(value: min(position, track.duration), total: max(track.duration, 1))
            HStack {
                Text(Self.time(position))
                Spacer()
                Text(Self.time(track.duration))
            }
            .font(.caption.monospacedDigit())
            .foregroundStyle(.secondary)
        }
    }

    private func control(_ label: String, _ symbol: String, _ command: PlaybackCommand) -> some View {
        Button { Task { await session.send(command) } } label: {
            Image(systemName: symbol).frame(width: 44, height: 44).contentShape(.rect)
        }
        .accessibilityLabel(label)
    }

    private static func time(_ seconds: TimeInterval) -> String {
        Duration.seconds(seconds).formatted(.time(pattern: .minuteSecond))
    }
}
