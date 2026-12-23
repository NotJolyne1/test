import ActivityKit
import AppIntents
import SwiftUI
import WidgetKit

@main
struct LyricLaneWidgets: WidgetBundle {
    var body: some Widget { NowPlayingActivityWidget() }
}

struct NowPlayingActivityWidget: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: NowPlayingAttributes.self) { context in
            ActivityLayout(state: context.state, isStale: context.isStale)
        } dynamicIsland: { context in
            DynamicIsland {
                DynamicIslandExpandedRegion(.center) {
                    TrackHeading(state: context.state).multilineTextAlignment(.center)
                }
                DynamicIslandExpandedRegion(.bottom) {
                    PhoneDetails(state: context.state, isStale: context.isStale)
                }
            } compactLeading: {
                Image(systemName: context.state.pausedProgress == nil ? "music.note" : "pause.fill")
            } compactTrailing: {
                Text(context.state.title).lineLimit(1).frame(maxWidth: 72)
            } minimal: {
                Image(systemName: "music.note")
            }
        }
        // `.small` is the size CarPlay Dashboard and the Apple Watch Smart Stack use.
        .supplementalActivityFamilies([.small])
    }
}

private struct ActivityLayout: View {
    @Environment(\.activityFamily) private var family
    let state: NowPlayingAttributes.ContentState
    let isStale: Bool

    var body: some View {
        if family == .small {
            // Glanceable and lyric-free by design. See NowPlayingAttributes.
            VStack(alignment: .leading, spacing: 6) {
                TrackHeading(state: state)
                TrackProgress(state: state, isStale: isStale)
            }
            .padding()
        } else {
            VStack(alignment: .leading, spacing: 10) {
                TrackHeading(state: state)
                PhoneDetails(state: state, isStale: isStale)
            }
            .padding()
        }
    }
}

private struct TrackHeading: View {
    let state: NowPlayingAttributes.ContentState

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(state.title).font(.headline).lineLimit(1)
            if !state.artist.isEmpty {
                Text(state.artist).font(.subheadline).foregroundStyle(.secondary).lineLimit(1)
            }
        }
    }
}

private struct PhoneDetails: View {
    let state: NowPlayingAttributes.ContentState
    let isStale: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if !isStale, let line = state.currentLine {
                Text(line).font(.title3.weight(.semibold)).lineLimit(2)
                if let next = state.nextLine {
                    Text(next).font(.subheadline).foregroundStyle(.secondary).lineLimit(1)
                }
            }
            HStack {
                TrackProgress(state: state, isStale: isStale)
                Button(intent: SyncNowPlayingIntent()) {
                    Image(systemName: "arrow.clockwise")
                }
                .accessibilityLabel("Sync with Spotify")
            }
        }
    }
}

private struct TrackProgress: View {
    let state: NowPlayingAttributes.ContentState
    let isStale: Bool

    var body: some View {
        if isStale {
            Text("Song may have changed").font(.caption).foregroundStyle(.secondary)
        } else if let progress = state.pausedProgress {
            ProgressView(value: progress)
        } else {
            ProgressView(timerInterval: state.startedAt...state.endsAt, countsDown: false,
                         label: { EmptyView() }, currentValueLabel: { EmptyView() })
        }
    }
}
