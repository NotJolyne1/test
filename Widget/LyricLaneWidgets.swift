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
            CarCard(state: state, isStale: isStale)
        } else {
            VStack(alignment: .leading, spacing: 10) {
                TrackHeading(state: state)
                PhoneDetails(state: state, isStale: isStale)
            }
            .padding()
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
