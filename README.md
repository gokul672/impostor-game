# IMPOSTOR — multiplayer word party game

A mobile-first static browser game for friends who discuss their clues on a separate WhatsApp call. This release implements the host-authoritative game, room IDs, role privacy, speaking turns, voting, results and scorecards. It is a **development build**, not a verified production deployment. See the limitations below before inviting a group.

## Deploy for free with GitHub Pages

1. Extract the ZIP. Open the extracted `impostor-game` folder.
2. Create a **public** repository named `impostor-game` in your GitHub account. Do not add a conflicting README.
3. Upload the **contents** of the folder (including `index.html`, `css`, `js`, `assets`, and `.nojekyll`) into the repository root. If the browser upload does not include hidden files, `.nojekyll` can be created directly on GitHub; it is optional for this structure. Do not upload just the ZIP, or nest the website under another folder.
4. Commit to the `main` branch. In **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/(root)**, then Save.
5. Open the Pages URL after GitHub reports deployment success: `https://YOUR-USERNAME.github.io/impostor-game/`.
6. Enter a name, select Create game, and share the displayed six-digit code. Friends open the same website, enter their own name, choose Join game, and enter that code. The host starts once everyone is in the lobby.

The game has no Firebase, database account, paid subscription, API key, build command or dedicated server. It uses PeerJS 1.5.5 (MIT, loaded from a pinned jsDelivr CDN URL) with the default PeerJS Cloud signaling service and WebRTC data channels. The host browser is the authoritative server. Keep it open and connected.

## Game rules

- 3–12 players, exactly one impostor per round. Host is a participant too.
- Normal players share a secret word and category; impostor receives the category but not the selected word. Show/Hide Word controls are local to each normal player. All players press I'm Ready.
- A Web Crypto randomized Fisher–Yates order is generated each round. Players give one verbal clue on WhatsApp, then the current speaker taps Done. No microphone access or clue typing is required. After all turns, voting unlocks automatically.
- Everyone votes for one other player, including the impostor. Votes are locked; targets and totals stay private until the last vote. The results appear automatically.
- **Points:** normal team wins if the impostor uniquely receives the most votes; each normal player gets 100 and the impostor gets 0. Otherwise, including ties, the impostor earns `(number of round players − 1) × 100` and normal players get 0. Prior points never disappear. A four-player round always distributes 300 points.
- The host controls Next Round and End Game; fixed round limits may also end the match automatically. End Game during an unfinished round keeps previous scores and awards no new points. Play Again explicitly resets the match. See the scorecard in the game menu or after every completed round.
- A disconnected required participant pauses the active round; the host may cancel the round. To continue the locked roster, reconnect that participant; otherwise end the match and Play Again with the remaining players.

## Project layout

- `index.html`: application entry; loads pinned PeerJS from CDN.
- `css/style.css`: responsive dark mobile UI.
- `js/app.js`: screen rendering, controls, PeerJS transport, reconnect and storage.
- `js/engine.js`: game state, secure random selection, authorization, voting, scores.
- `js/categories.json`: 20 categories × 20 words (400 unique names).
- `assets/images/`: 200 original SVG illustrations (simple stylized artwork).
- `assets/image-manifest.json`, `assets/MISSING_IMAGES.txt`: precise asset coverage.
- `tests/`: Node engine tests and a development-only browser harness.

## Known limitations / incomplete requirements

1. **External multiplayer not verified.** The environment could not resolve the CDN hostname or access the PeerJS Cloud service. The real application uses PeerJS, not the test harness. An actual cross-network game with separate phones must be tested after deployment. The browser automation attempt was blocked by an administrator navigation policy; no full UI or WebRTC test pass is claimed.
2. **Image coverage: 200/400.** All 400 words are present, but only 200 have original vector illustrations. Some illustrations are stylized and have not been individually visually reviewed; the remaining 200 show the secret word with a neutral missing-illustration message. `assets/MISSING_IMAGES.txt` lists each missing asset. No external image requests are made during play. To add art, create the image file, set its `image` value in categories.json, and update the manifest. The artwork is original to this project; do not describe it as photographs.
3. PeerJS is pinned to 1.5.5 but loaded from CDN rather than bundled locally because network downloads were unavailable. The application displays an error if the script cannot load. For an offline local bundle, obtain the official release and MIT license, store it in `vendor/`, and change the script tag. Free signaling availability is not guaranteed; NAT/firewall policies may need a TURN relay. GitHub Pages itself does not provide signaling or backend persistence.
4. Host and guest session recovery is best-effort via browser storage and the saved room identity. Refresh the host and use Resume previous room; guests can reconnect. Permanent host loss or storage deletion can end the session. Mobile OS suspension and WhatsApp backgrounding may disrupt it. Do not use two tabs sharing one browser profile for real recovery testing; use separate profiles/devices. No host migration or competitive anti-cheat. A malicious host can inspect the selected word and manipulate its local state.
5. The app is styled for mobile but visual rendering on actual devices has not been verified in this environment. Optional sound effects use a short synthesized cue rather than separate sound assets. The app has no external voice or video integration.

## Verification and local development

The deployed site needs no npm packages or build step. For local development, serve the folder over HTTP (localhost is a secure-context exception):

```bash
python -m http.server 8765
```

Open `http://localhost:8765/` (internet access still needed for PeerJS). Do not open index.html by double-clicking; the modules and JSON fetch need an HTTP origin.

With Node 22+, run `node --test tests/*.test.js`. The 11 tests verify the dataset, image paths, random ordering, private projections, host authority, turn validation, caught/escape/tie scoring, cumulative score integrity, pause/end behavior and fixed rounds. The result log is included. An optional Playwright test uses a test-only local signaling substitute with actual RTCPeerConnection data channels. It is **not** loaded by the production site. It could not run here due to the browser's navigation policy; the failed attempt is logged. To verify production, deploy and test on 3–4 separate phones, preferably across Wi-Fi and mobile networks. Check the lobby count, secret visibility, round order, vote synchronization, final points and reconnect behavior.

## Troubleshooting

- **Room not found / signaling timeout:** ensure the host has a room code displayed and has kept the page open. Check internet connectivity, use a different network, then retry.
- **Peer connection fails:** some network configurations block direct WebRTC or require a relay. There is no guaranteed free relay service bundled here.
- **Player disconnected:** reconnect using Resume previous room in the same browser. Host can cancel or end an interrupted round.
- **Blank page after upload:** confirm `index.html`, `js/categories.json`, and `css/style.css` are at the correct paths and that GitHub Pages has deployed the main branch root.

PeerJS documentation: https://peerjs.com/client/faq and https://peerjs.com/client/api/peer
