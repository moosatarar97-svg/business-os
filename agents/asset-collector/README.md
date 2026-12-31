# Asset Collector agent
Karta hai: har video ke liye saare assets jama karta hai — photos, cut-outs (background hata ke), AI images, textures, icons, SFX, music — aur har cheez ka source + licence likhta hai.
Playbook: `.claude/skills/asset-collecting/SKILL.md` · Memory: `memory.md`

| Folder | Kya hai | Status |
|---|---|---|
| `library/textures/` | grid-paper, paper-warm, paper-white, halftone-screen, dark-gradient | ✅ Ready |
| `library/overlays/` | film-grain, dust-scratches, vignette | ✅ Ready |
| `library/shapes/` | dashed-circle, censor-bar, highlight-marker | ✅ Ready |
| `library/cutouts/` | transparent PNGs (logon/cheezon ke cut-outs) — har video ke saath bharta hai | — |
| `library/photos/`, `ai-images/`, `icons/` | reusable cheezen | — |
| `projects/<video-slug>/` | ek video ke saare assets + `assets.md` (source & licence list) | — |
| `asset-log.md` | har asset ka record | ✅ |

Kaam ka flow: video-creator scene plan deta hai → asset-collector `projects/<slug>/` bharta hai → video-creator video banata hai.
