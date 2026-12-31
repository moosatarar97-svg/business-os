# Business OS — onboarding guide (read this first, every session)

This folder is the workspace for my **one agent: `creator-agent`** (`.claude/agents/creator-agent.md`).
It edits videos, collects assets, hunts ideas, replies to emails, prepares posts and reports.

## Before any job
1. Read `brand/brand-context.md` (who I am, audience, voice, visual style).
2. Read `memory.md` and follow every lesson in it.
3. Read the job's folder in `jobs/` (README + references).
4. Use the job's skill (playbook). Do not improvise a different workflow.

## Route every request to creator-agent
| Request | Skill | Folder |
|---|---|---|
| Make / edit a Short, Reel, TikTok, motion graphics video | `shorts-playbook` | `jobs/video/` |
| Collect images, cut-outs, textures, SFX for a video | `asset-collecting` | `jobs/assets/` |
| Find ideas, what to post, trends | `idea-research` | `jobs/ideas/` |
| Check inbox, reply to emails | `email-playbook` | `jobs/email/` |
| Post / schedule a finished video | posting-checklist | `jobs/posting/` |
| Weekly channel report | report-template | `jobs/reports/` |

## Global rules
- Every job works in ANY language: use the language I ask for, else the language of my message (emails: the sender's). See the language rule in `.claude/agents/creator-agent.md`.
- Never publish a post or spend more than 20 credits without my OK.
- Emails: auto-send replies ONLY for the REPLY category; BRAND DEAL and NEEDS ME get drafts; SPAM/SCAM is ignored (see `jobs/email/references/categories.md`).
- Facts in videos (money, dates, numbers) must come from a source; list sources in the video's output folder.
- Finished files go in the job's folder (e.g. `jobs/video/output/`). Ideas go in `jobs/ideas/ideas-bank.md`.
- When I give feedback that applies to FUTURE work, add a one-line lesson to the right section of `memory.md`. Do not save one-off edits.
- Shared brand files are in `brand/`; each job's references are in `jobs/<job>/references/`. They are the style to copy. If a folder is empty, ask me for examples before guessing.

## Folder map
```
CLAUDE.md  memory.md  REFERENCES-CHECKLIST.md
brand/          brand-context.md, fonts/, colors/, logo/, photos/
jobs/video/     references/(style-examples, sfx, music, broll, voice), output/
jobs/assets/    library/(textures, overlays, shapes, cutouts, photos, ai-images, icons), projects/, asset-log.md
jobs/ideas/     references/(niche.md, proven-outliers), ideas-bank.md
jobs/email/     references/(examples, faq.md, templates.md, categories.md), drafts/
jobs/posting/   references/(platforms.md, caption-templates.md, posting-checklist.md)
jobs/reports/   references/report-template.md, reports/
.claude/agents/creator-agent.md   .claude/skills/ (4 playbooks)
```
