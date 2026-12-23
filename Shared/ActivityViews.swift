import SwiftUI

/// The `.small` layout: CarPlay Dashboard and Apple Watch Smart Stack.
struct CarCard: View {
    let state: NowPlayingAttributes.ContentState
    let isStale: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if state.showsLyricsInCar, !isStale, let line = state.currentLine {
                // One line at a time, as large as fits, so a glance is enough.
                Text(line).font(.title2.bold()).lineLimit(2).minimumScaleFactor(0.6)
                Text("\(state.title) · \(state.artist)")
                    .font(.caption).foregroundStyle(.secondary).lineLimit(1)
            } else {
                TrackHeading(state: state)
            }
            TrackProgress(state: state, isStale: isStale)
        }
        .padding()
    }
}

struct TrackHeading: View {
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

struct TrackProgress: View {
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
