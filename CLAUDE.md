# Business OS — onboarding guide (read this first, every session)

This folder is the workspace for my agents. Before any job:
1. Read `brand/brand-context.md` (who I am, audience, voice, visual style).
2. Read the agent's own folder in `agents/<agent>/` (README, references, `memory.md`) and follow every lesson in `memory.md`.
3. Use the matching agent and its skill (below). Do not improvise a different workflow.

## Which agent for which job
| Request | Agent | Skill |
|---|---|---|
| Make a Short / Reel / TikTok, motion graphics video, "make a video about X" | `video-creator` | `shorts-playbook` |
| Collect images, cut-outs, textures, SFX for a video | `asset-collector` | `asset-collecting` |
| "Find ideas", "what should I post", trends | `idea-hunter` | `idea-research` |
| Reply to emails, check inbox, draft replies | `email-responder` | `email-playbook` |
| Post / schedule a finished video, captions + hashtags | `publisher` | — |
| Weekly channel report, what worked | `analytics-reporter` | — |

## Global rules
- Never send an email, publish a post, or spend more than 20 credits without my OK.
- Facts in videos (money, dates, numbers) must come from a source; list sources in the output folder.
- Finished files go in the agent's folder (e.g. `agents/video-creator/output/`). Ideas go in `agents/idea-hunter/ideas-bank.md`.
- When I give feedback that applies to FUTURE work, add a short lesson to that agent's `memory.md`. Do not save one-off edits.
- Shared brand files are in `brand/` (fonts, colors, logo, photos); each agent's references are in `agents/<agent>/references/`. They are the style to copy. If a folder is empty, ask me for examples before guessing.

## Folder map
```
brand/                 brand-context.md, fonts/, colors/, logo/, photos/
agents/video-creator/  references/(style-examples, sfx, music, broll, voice), output/, memory.md
agents/asset-collector/ library/(textures, overlays, shapes, cutouts, photos, ai-images, icons), projects/, asset-log.md, memory.md
agents/idea-hunter/    references/(niche.md, proven-outliers), ideas-bank.md, memory.md
agents/email-responder/references/(examples, faq.md, templates.md, categories.md), drafts/, memory.md
agents/publisher/      references/(platforms.md, caption-templates.md, posting-checklist.md), memory.md
agents/analytics-reporter/ references/report-template.md, reports/, memory.md
.claude/agents/        agent definitions   .claude/skills/  playbooks
```
