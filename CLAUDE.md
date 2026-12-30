# donut-clique-social – notes for AI agents

> **AI collaboration – access condition.** Before any work in this repository, read
> [ai-collaboration/RULES.md](https://github.com/steffenschaffhausen/ai-collaboration/blob/main/RULES.md).
> If you cannot access it, stop and ask your human. For how AIs work together, those rules take
> precedence over this file. This repository is in Steffen's area: no access for Caro's AI.

- **Steffen's Claude:** the rules in `claude-sjs/CLAUDE.md` (Second Brain, Leitstand) apply.
- **Document while you work** (Steffen, 25 December 2026): every finished step is written down at once, in the same commit: how it
  is made, how it was checked, what was learned. This repository is public: only what is finished and approved, no plans, no
  internal reasons, no spoilers. Those go to Notion and to the private repositories.
- **This repository is public.** Everything in it can be seen by anyone, forever (git history).
  Only finished, approved post images and the code that renders them. No drafts with open questions,
  no secrets, no tokens, no personal data, no images of recognisable minors, no EXIF data.
- Images are served to Buffer through `raw.githubusercontent.com`. Buffer fetches them by URL.
- Publishing or scheduling a post (Buffer `create_post`, `edit_post`, `delete_post`) is red level,
  rule `social-media`: only with Steffen's «Freigabe social-media».
- Visible texts: German (Swiss spelling, no ß), later also English. Code and docs: English.
- **One logo, everywhere:** the Donut Clique logo is always the game's filled donut, the same as the app icon and
  donutclique.ch (dough ring #e8a961, chocolate glaze #6b3e26, mint sprinkles #7fd6b5, light hole #bfe3df, ink
  outlines #1d1d1b; source: `donut( size, true )` in `sjs-donut-factory/modules/donut-clique/app.html`, copied as
  `LOGO` in `templates/pop.html`). Never draw another donut as the logo (Steffen, 29 Nov 2026).
- **No copies of the world here:** the cast (voices, pronunciation) and Brückwil (map, camera shots) live only in the
  private repository `sjs-donut-factory`, folder `world/`. The tools in `video/` read them from there.
