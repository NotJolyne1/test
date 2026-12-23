# LyricLane

An iPhone app that detects what Spotify is playing, finds synced lyrics and follows the song without any input. In the car, it puts the song, artist and progress on the CarPlay Dashboard.

**Lyrics appear on the iPhone, not on the CarPlay screen.** Apple's CarPlay guide says: "Never show song lyrics on the CarPlay screen." [docs/PLATFORM-LIMITS.md](docs/PLATFORM-LIMITS.md) explains this and the other limits.

## Before you use it

- **Spotify's rules are against this kind of app.** Its [compliance page](https://developer.spotify.com/compliance-tips) lists syncing its recordings with lyrics as something that breaks its policy. Spotify could disable your Client ID. Read the current [policy](https://developer.spotify.com/policy) and decide for yourself. Don't publish the app without Spotify's written permission.
- **The app must stay open on the phone to follow every song.** iOS suspends it shortly after you leave it or lock the screen.
- **Reading lyrics while driving is dangerous.** The phone view is for passengers.

## What you need

- A Mac with Xcode 26 or later, and an iPhone on iOS 18 or later. The CarPlay Dashboard card needs iOS 26.
- An Apple ID added to Xcode. A free one works, but the app then expires after 7 days and must be reinstalled.
- Spotify Premium on the account that owns the Spotify developer app.

## 1. Create a Spotify app

1. Open the [Spotify dashboard](https://developer.spotify.com/dashboard) and choose **Create app**.
2. Add this redirect URI exactly: `lyriclane://spotify-callback`
3. Select **Web API**, then save.
4. If someone else will sign in, add their Spotify email under **User Management**. Development Mode allows five users.
5. Copy the **Client ID**. The app never needs the client secret.

## 2. Build and install

1. Open `LyricLane.xcodeproj`.
2. For both the **LyricLane** and **LyricLaneWidgets** targets, open **Signing & Capabilities** and choose your team.
3. Change the bundle identifiers to your own. The widget's must start with the app's, for example `com.you.lyrics` and `com.you.lyrics.widgets`.
4. Connect the iPhone, select it and press Run. Turn on Developer Mode on the phone if asked.
5. In the app, paste your Client ID and tap **Connect Spotify**.

No entitlements are needed, so there is no entitlements file.

## 3. Lyrics sources

| Source | Setup | Timing |
|---|---|---|
| [LRCLIB](https://lrclib.net) | None, on by default | Usually by line |
| [Musixmatch](https://developer.musixmatch.com) | Paste your own API key in Settings | By line or word, if your plan includes it |

LRCLIB lyrics are contributed by its community, and it does not state that songwriters licensed them. Musixmatch is the licensed option. Its lyrics are kept in memory only, never saved to disk. Check your Musixmatch agreement for display and tracking duties before relying on it.

To add a source, conform to `LyricsProvider` and list it in `SettingsManager.makeProviders`.

## 4. Set up the car

1. In **Shortcuts > Automation**, create one for **CarPlay > Connects**, set to **Run Immediately**.
2. Add LyricLane's **Sync Now Playing** action.

When CarPlay connects, the current song goes onto the Dashboard. For it to keep following, open LyricLane on the phone and leave it open. The app keeps the screen on while music plays.

## 5. Test CarPlay

**Simulator:** run the app, then choose **I/O > External Displays > CarPlay**. Spotify is not available there, so sign in and play on another device. The app follows your whole account.

**In the car:**

1. Connect CarPlay and open its Dashboard, the split-screen view.
2. Play a song in Spotify with LyricLane open on the phone. The card shows title, artist and progress.
3. Skip, pause and seek. The card should follow within about 4 seconds.
4. Lock the phone. After about 30 seconds the app is suspended. When the song should have ended, the card says "Song may have changed".

If lyrics run early or late, adjust **Settings > Offset**. **Settings > Diagnostics** shows the log.

## Automated tests

- `swift test --package-path LyricsCore` covers parsing, matching, sync, sign-in, retry and caching. It runs on macOS and Linux.
- Pressing Command-U in Xcode also drives the whole app on a simulator with scripted Spotify and lyrics responses.
- GitHub Actions runs both on every push.

## Code map

| Part | Files |
|---|---|
| Spotify | `SpotifyAuthorization`, `SpotifyManager` (core), `SpotifyAuthentication` (sign-in page) |
| Playback tracking | `PlaybackMonitor` |
| Lyrics | `LyricsProvider`, `LRCLIBProvider`, `MusixmatchProvider`, `LyricsManager`, `TrackMatcher`, `LRCParser`, `CacheManager` |
| Sync | `LyricsSynchronizer` |
| Coordination | `NowPlayingSession` |
| CarPlay | `CarPlayManager` (connection status), `LiveActivityManager`, `Widget/` |
| Background | `BackgroundManager`, `Shared/SyncIntent` |

`LyricsCore/` has no Apple UI code. `App/`, `Shared/` and `Widget/` are the iOS layer.
