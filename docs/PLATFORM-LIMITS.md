# Platform limits

Researched December 2026. Apple's, Spotify's and Musixmatch's sites could not be opened directly from the build environment, so these findings come from search extracts of the linked pages. Points marked † come from general knowledge and were not confirmed. Check the originals before relying on exact wording.

## Can lyrics appear in CarPlay?

Not in a published CarPlay app. The [CarPlay Developer Guide](https://developer.apple.com/download/files/CarPlay-Developer-Guide.pdf) (October 2026) says under its guidelines for audio apps: "Never show song lyrics on the CarPlay screen."

That guide sets the terms for apps Apple approves. A Live Activity needs no approval, so a privately installed app can technically show lyrics there, and this one does. Turn off **Lyrics on CarPlay** before giving the app to anyone else.

| Approach | Result |
|---|---|
| Native CarPlay audio app | Needs Apple to grant `com.apple.developer.carplay-audio`. The app must primarily be an audio app, and this one plays nothing. Lyrics are forbidden even if it is granted. |
| Another category (navigation, communication, voice and so on) | The app must primarily provide that feature. Using one to show lyrics would misrepresent the app. |
| Custom drawing | CarPlay apps use Apple's fixed templates. Only navigation apps draw their own content, for maps.† |
| Now Playing screen | It belongs to the app playing audio, which is Spotify. There is no public way to add text to another app's screen.† |
| **Live Activity on the Dashboard** | **Used here.** It works for any app from iOS 26, with no entitlement. It cannot be interactive in CarPlay. |

The app contains no CarPlay scene. Without the entitlement it would never appear in a car, and including it would only look like CarPlay support.

### What needs Apple's approval

Nothing in this app does. A native CarPlay app would need a [category entitlement](https://developer.apple.com/documentation/carplay/requesting-carplay-entitlements), which this app does not appear to qualify for.

## Background operation

iOS has no background mode for watching another app's playback. The app uses these mechanisms:

| Mechanism | What it gives |
|---|---|
| Open on the phone | Full operation. |
| Silent audio loop | Full operation while locked. On by default, for private use only. |
| Background task | About 30 seconds after leaving the app.† Lyrics continue on the Lock Screen for that time. |
| Live Activity | The progress bar keeps moving while the app is suspended. Marked out of date when the song should have ended. Lasts up to eight hours. |
| Shortcuts automation or sync button | Wakes the app once to check the current song. |
| Background refresh | Occasional checks at times iOS chooses, often long apart. |

The silent loop uses the documented audio background mode and mixes with Spotify rather than pausing it. App Review rejects this use because the app has nothing to play. **Keep Following When Locked** turns it off. It is not a guarantee: iOS can still close the app when memory is short, and after a restart or a swipe in the app switcher it must be opened again.

A server could follow Spotify and send updates to the Live Activity by push. That is Apple's supported way to keep the card current with the phone locked. It needs a paid Apple developer account, a server you run and your Spotify token stored on it, so it is not included.

## Spotify

- **Lyrics:** [Spotify's compliance page](https://developer.spotify.com/compliance-tips) lists syncing its recordings with lyrics as a disallowed use. The policy also restricts mixing its content with other services', naming lyrics. Updated terms apply to existing developers from [7 January 2027](https://developer.spotify.com/blog/2026-12-08-updates-to-spotify-for-developers).
- **Development Mode:** since [February 2026](https://developer.spotify.com/blog/2026-02-06-update-on-developer-access-and-platform-security) the app owner needs Premium, each developer gets one Client ID, and each app allows five users. New apps can use fewer endpoints. The app relies on the player endpoints (`/me/player`), whose place on the reduced list could not be confirmed.
- **Sign-in:** refresh tokens [expire six months after sign-in](https://developer.spotify.com/blog/2026-06-18-refresh-token-expiration), so you will need to reconnect about twice a year.
- **No push updates:** the Web API has to be polled. The app asks every 4 seconds while playing, sooner near the end of a song, less often when paused or in Low Power Mode, and waits as long as Spotify asks when rate limited.
- **iOS SDK not used:** it reports playback instantly, but Spotify advises disconnecting when the app goes inactive, and connecting can require switching to Spotify. The Web API also covers other devices.

## Sync accuracy

Spotify reports position in milliseconds without saying when it was measured. The app assumes the middle of the network round trip, so the error is at most half of it, typically under 0.2 seconds.† A seek or skip made in Spotify is noticed within about 4 seconds. Between checks the app uses its own clock, and it wakes only when a line or word changes.

Lyrics timing is discarded when a source's recording differs in length by more than 3 seconds, since it is probably another edit. Live, remix, acoustic and similar versions must match.
