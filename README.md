# Die Donut Clique – Social Media

Post images and videos for the story game [Die Donut Clique](https://donutclique.ch) by Steffen Schaffhausen: Instagram
([@donut.clique](https://instagram.com/donut.clique)), TikTok and YouTube (channel links in the footer of [donutclique.ch](https://donutclique.ch)).

This repository is public. It holds only what is finished and approved, and the code that makes it.

| Folder | What |
|---|---|
| `templates/pop.html` | pop-art comic components (bursts, halftone, rays, balloons) in the game's colours and fonts |
| `templates/render-pop.js` | renders `posts.json`: carousels and singles as PNG (1080×1350), reels as MP4 (1080×1920, 30 fps) |
| `templates/game-scenes.js` | the game's scene pictures, drawn by the game itself in a browser page (the game draws them in code, so they cannot be read as data); posts take them without figures, films with the friends; nothing is copied |
| `templates/game.js` | takes the clique's portraits and the fonts from the game (`sjs-donut-factory`, checked out next to this one, or `GAME_DIR`); no copies here |
| `templates/sound.py` | original soundtrack for the reels: 160 BPM beat in F minor plus comic sound effects synced to the animation (numpy/scipy, no samples) |
| `posts/<nr>-<slug>/` | one folder per post: `slide-N.png` or `reel.mp4` + `cover.png`, and `caption.md` |
| `video/published/` | finished, approved videos (list below) |
| `video/` | Erzähl-Werkstatt: tools for voices and videos ([video/README.md](video/README.md)); the cast and Brückwil themselves live in `sjs-donut-factory/world/` |

Render (needs `sjs-donut-factory` next to this repository): `node templates/render-pop.js [id ...]`, then `python3 templates/sound.py [id ...]` for the reels (needs Playwright with Chromium and ffmpeg).

## Finished videos

| Folder in `video/published/` | What | Approved |
|---|---|---|
| `01-leo.mp4` … `05-vreni.mp4` | the series «Die Donut Clique stellt sich vor» | 30 November 2026 |
| `06-fuenf-minuten-allein.mp4` | the sketch «5 Minuten allein» | 30 November 2026 |
| `weihnachten/` | seven Christmas greetings, `w1` to `w7` | 23 December 2026 |
| `sommer-2-7-0/` | for version 2.7.0 of the game: the trailer «Boss?» (`t-boss.mp4`) and five clips, 9:16, −14 LUFS, subtitles at the top | 25 December 2026 |
| `grosse-pause/` | «Grosse Pause», the school sketches for YouTube Shorts: `kurz-weg`, `der-vortrag`, `23-58-uhr`, `der-bildschirm`; on the branch `claude/exciting-pasteur-n320xs` | 30 December 2026 |
| `festtage/` | three Shorts for 1, 2 and 3 January 2027: `das-ganze-jahr`, `nie-wieder`, `morgen-ist-schule`; on the branch `claude/exciting-pasteur-n320xs` | 31 December 2026 |

The series of 30 November comes from the tools here; the Christmas greetings and `sommer-2-7-0/` are drawn and scored with the film
tools of the game (private repository).

On 25 December 2026 the folder `video/published/`, `video/werkstatt/stretch.py` and `sketch.py` lie on the branch `claude/donut-clique-gameplay-redesign-td4982`,
not on `main`.

## From an idea to a post

1. Idea and script in the editorial plan (Redaktionsplan, Notion); every story is checked against the story log of the game first.
2. Voices, then pictures and sound. Steffen approves each of them.
3. Only the finished file comes here: no drafts, no music as a file of its own, no metadata (`ffprobe`, `exiftool` show none).
4. Buffer (TikTok, Instagram) or our own upload tool (YouTube, since 30 December 2026) fetches it from `raw.githubusercontent.com`, best with the commit in the address, so that it cannot change afterwards.
5. Steffen approves scheduling. After it: compare every post in Buffer with the plan (channel, time, text, video).

What the texts keep to: no request to buy addressed to young people, the note that voices are made by AI and the licences in every video
description, no data of followers anywhere.
