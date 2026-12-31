---
name: asset-collecting
description: How to collect, prepare and log assets for one video. Use whenever gathering images, cut-outs, textures, icons, music or SFX for a video.
---
1. **Read the scene plan** (from video-creator or `agents/video-creator/output/<slug>/script.md`). Make a list: scene → what visual is needed → which style (A cinematic / B grid kinetic / C editorial collage).
2. **Check library first** — `agents/asset-collector/library/` and `agents/video-creator/references/sfx/`.
3. **Real people / places / objects** → search Wikimedia Commons (API: `https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srsearch=...`), then Pexels/Pixabay/Unsplash. Download the largest size. Record page link + licence + author.
4. **Cut-outs** → remove background (`pip install rembg` then `rembg i in.jpg out.png`), save as transparent PNG in `projects/<slug>/` and a copy in `library/cutouts/`.
5. **Style treatment** (so assets match the style):
   - A cinematic: desaturate background, keep subject in colour, add `overlays/film-grain.png` + `vignette.png`.
   - B grid kinetic: subject cut-out on `textures/grid-paper.png`, `shapes/dashed-circle.png` around it, soft drop shadow.
   - C editorial: black & white, high contrast, `textures/halftone-screen.png`, `shapes/censor-bar.png` where needed.
6. **Missing visuals** (ancient markets, concepts, historical scenes with no photo) → AI image (vidIQ / OpenArt) in the chosen style. Quote price first.
7. **Icons** → simple SVG/PNG drawn in code or from free icon sets (Lucide, Tabler — MIT licence).
8. **SFX / music** → reuse references; else Pixabay / generated (ask about credits).
9. **Write `projects/<slug>/assets.md`** and append every new asset to `agents/asset-collector/asset-log.md`.
10. Hand back: list of files per scene + anything still missing.
