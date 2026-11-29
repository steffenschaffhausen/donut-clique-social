# Die Donut Clique – Social Media

Post images for the Instagram account [@donut.clique](https://instagram.com/donut.clique), the story game
[Die Donut Clique](https://steffenschaffhausen.com/?sjs_game=donut-clique) by Steffen Schaffhausen.

| Folder | What |
|---|---|
| `templates/pop.html` | pop-art comic components (bursts, halftone, rays, balloons) in the game's colours and fonts |
| `templates/render-pop.js` | renders `posts.json`: carousels and singles as PNG (1080×1350), reels as MP4 (1080×1920, 30 fps) |
| `templates/portraits.json`, `templates/scenes.json` | the clique's portraits and the game's backgrounds (without the player's own figure) |
| `posts/<nr>-<slug>/` | one folder per post: `slide-N.png` or `reel.mp4` + `cover.png`, and `caption.md` |

| `templates/sound.py` | sound for the reels: comic sound effects synced to the animation, under either an original 160 BPM beat in F minor (numpy/scipy, no samples) or a licensed track named in `posts.json` (`sound.music`) |

Render: `node templates/render-pop.js [id ...]`, then `python3 templates/sound.py [id ...]` for the reels (needs Playwright with Chromium and ffmpeg).

**Licensed music** (idea in progress: one style per character, e.g. jazz hip-hop for the whole clique): royalty-free
tracks from Pixabay. `posts.json` keeps title, artist, source, licence and the start in the track. The MP3 itself is
never committed here: it lives in the private repository `claude-sjs` under `assets/music/` (checked out next to this
one), or set `MUSIC_DIR`. Currently: `18-finale` with
«Jazz Hop 2 – Early Day Vibe Beat» by TopSecretMusicNetwork (CC0 / Pixabay Content License).

Planning and approval live in Notion (Redaktionsplan). Publishing runs through Buffer, scheduled
once a week after approval.
