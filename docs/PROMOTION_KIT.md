# UPAW Product Story and Promotion Kit

**Reviewed:** 2026-12-04

**Project:** [Universal Persistent Agent Workflow](https://github.com/Misty4119/upaw)

This kit helps people understand UPAW quickly and gives its maintainer channel-
specific starting points. Adapt every post to your own voice and the destination
community. No launch content in this document has been posted.

## The product in one sentence

UPAW gives AI agents one portable workflow that scales effort to the task,
keeps authority with the host, checks outcomes against evidence, and leaves a
clear next step.

The intended first impression is a path from **intent to evidence**, not a wall
of feature cards. The five checkpoints are:

1. **Orient** — define the outcome and constraints.
2. **Adapt** — choose effort proportionate to risk and uncertainty.
3. **Act** — stay within the host's tools and permissions.
4. **Verify** — check what actually changed.
5. **Continue** — stop, hand off, or resume with a useful next step.

UPAW is a workflow framework with a portable main skill, focused components,
and optional local utilities. It does not provide a hosted agent, grant tool
permissions, guarantee background persistence, or replace the host's isolation.

## Visual direction

Three directions were considered:

| Direction | Tradeoff | Decision |
| --- | --- | --- |
| Marketplace dashboard with many cards | Familiar to skill directories, but repeats directory-style density and makes UPAW look like a loose catalog. | Do not use as the product hero. |
| Terminal-first reference page | Immediately technical and compact, but makes a workflow product feel like a command list. | Keep commands in the installation guide and one primary CTA. |
| Editorial workflow journey | Makes the product's sequence legible, allows progressive disclosure, and has room for an honest authority boundary. | Use on the product site, README, and launch visuals. |

The approved indigo/teal hub-and-loop mark stays intact. The product page uses a
single path, a short installation command, and one optional overview video;
host-specific install routes are collapsed until requested. Images support the
story instead of adding decoration to every section. The page has no analytics,
third-party fonts, auto-playing video, or scroll-triggered motion.

## Assets

| File | Purpose | Notes |
| --- | --- | --- |
| `site/assets/upaw-social-card.png` | GitHub / Open Graph preview | 1280×640 PNG; below 1 MiB for GitHub's social-preview limit. |
| `site/assets/upaw-workflow-diagram.png` | English README workflow diagram | 1280×640; concise, accessible copy is also in the README. |
| `site/assets/upaw-workflow-diagram.zh-TW.png` | Traditional Chinese README workflow diagram | 1280×640. |
| `site/assets/upaw-workflow-art.png` | Product-site hero and source image for derived assets | AI-generated illustrative art, not a product screenshot. |
| `site/assets/upaw-overview-15s.mp4` | Silent, user-controlled five-stage overview | 1280×720, 15 seconds; English visual labels and English/Traditional Chinese subtitle tracks. It is an illustration, not a live agent recording. |
| `site/assets/upaw-overview-poster.png` | Video poster | 1280×720. |
| `site/assets/upaw-overview.en.vtt` and `site/assets/upaw-overview.zh-TW.vtt` | Video subtitles | Five timed cues per language. |

The included source artwork was generated for UPAW's visual identity using the
image-generation capability available during this work. The exact model name
and version were not exposed by that tool, so this project does not claim a
specific model version. The existing UPAW logo was not regenerated or altered.

The derived graphics and video can be regenerated from the checked-in source
art with Pillow and FFmpeg:

```sh
python -m pip install Pillow
python site/promo/render_assets.py
```

FFmpeg must be available on `PATH`. Traditional Chinese output also requires a
CJK font; the renderer detects Microsoft JhengHei, PingFang, or Noto Sans CJK.
These are optional asset-production tools, not UPAW runtime dependencies.
Rendering may vary with the installed Pillow, FFmpeg, and font versions; the
checked-in media files are the reviewed release assets.

## Platform-specific starting points

These drafts are written in English for the repository's main audience, with
Traditional Chinese alternatives where short-form text benefits from them.
Before publishing, make them personal, verify the current platform rules, and
use the channel's own account and media controls. The accompanying
[channel research](PROMOTION_CHANNEL_RESEARCH.md) records the source links,
requirements, and limits checked on 2026-12-04.

### X — concise builder thread

**Post 1**

> Long-running agent work needs more than a prompt. UPAW is one portable workflow for scaling effort to risk, keeping tool authority with the host, verifying outcomes, and leaving a useful next step. Open source, Apache-2.0. Try the 15-second overview: https://misty4119.github.io/upaw/

**Follow-up**

> Start with the main skill: `npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex` — the full plugin and optional local Python tools are separate. What would make this easier to adopt in your agent setup?

**繁體中文短版**

> Agent 工作一旦跨任務或跨工作階段，就需要清楚的延續方式。UPAW 用一套可攜流程整理目標、投入、授權、驗證與下一步；開源採 Apache-2.0。先看 15 秒導覽：https://misty4119.github.io/upaw/

Avoid repeating the same copy as replies or posting it in bulk. Be present to
answer questions and distinguish the optional local runtime from the skill.

### LinkedIn — maker story

> I built UPAW after repeatedly seeing agent tasks lose their shape as they grew: too little planning for risky work, too much ceremony for simple work, and unclear evidence at handoff.
>
> UPAW is my attempt at one portable workflow that adapts its effort to the task: define the outcome, match the effort, act within the host's authority, verify what changed, and leave a clear next step. The host remains responsible for models, tools, identity, and permissions.
>
> The project is open source under Apache-2.0. The main skill installs through the community Skills CLI; an optional Python runtime keeps local records on the user's machine. I'd value feedback on where the install and first-run experience still feels unclear.
>
> Product overview and source: https://misty4119.github.io/upaw/

Rewrite this in the maintainer's own experience and voice. Attach the workflow
diagram or short subtitled video; do not use generic engagement prompts.

### Bluesky — open-source conversation

> I built UPAW to make complex agent work easier to continue and verify: one workflow that scales effort to risk, while the host keeps control of tools and permissions. It's Apache-2.0 and installs as a portable skill. 15-second overview: https://misty4119.github.io/upaw/

**繁體中文短版**

> 我做了 UPAW，想讓複雜的 Agent 工作更容易延續與驗證：依風險調整投入，工具與權限仍由宿主控制。Apache-2.0 開源，可安裝為可攜式 Skill。https://misty4119.github.io/upaw/

Attach the 15-second MP4 and select the matching subtitle track where
available. Provide image/video alt text in the platform's accessibility field.

### Mastodon — community update

> I have opened UPAW, my portable workflow framework for AI agent work, under Apache-2.0. It scales planning to task risk, keeps tool authority with the host, and makes verification and handoff explicit. The short site has the workflow, install command, and an illustrated 15-second overview: https://misty4119.github.io/upaw/
>
> #OpenSource #AI #Agents

Choose only tags that fit the selected server and local community. Instance
policies differ; include descriptive alt text for the attached diagram.

### Reddit — lead with a real engineering question

Do not cross-post a launch template. In a subreddit that permits project
sharing, write a post around one concrete lesson from building UPAW, for
example:

- How should an agent workflow scale planning effort to risk without adding
  ceremony to routine work?
- What evidence should a workflow checkpoint preserve for a reliable handoff?
- Where should a portable skill stop and leave tool authorization to its host?

Describe the approach and tradeoffs, disclose that you maintain UPAW, and link
only if that community's rules permit it. Read the current subreddit rules and
contribute to the discussion after posting.

### Product Hunt — launch listing

- **Product name:** UPAW — Universal Persistent Agent Workflow
- **Tagline:** A portable workflow for complex AI agent work
- **Description:** UPAW helps AI agents plan proportionately, act within host
  authority, verify outcomes, and continue work with clear next steps. It is an
  Apache-2.0 open-source framework with a portable main skill and optional
  local utilities.
- **Product URL:** `https://misty4119.github.io/upaw/`
- **Source URL:** `https://github.com/Misty4119/upaw`
- **Gallery:** social preview, workflow diagram, and the 15-second subtitled
  overview. Use the actual assets in this repository.
- **Maker comment:** Explain what recurring problem led to UPAW, what the
  workflow does and leaves to the host, and ask a specific question about
  installation or first use.

Product Hunt requires the maker to use a personal account and current account
eligibility rules apply. Do not request votes or mass-message users; featuring
is not guaranteed.

### Hacker News and DEV Community

No paste-ready announcement is supplied for either platform. Hacker News
currently says Show HN submissions are temporarily restricted and explicitly
prohibits generated or AI-edited text; if that changes, the maintainer must
write the submission and comments from scratch and be available to discuss the
work. DEV's current AI disclosure rules are in transition, and its published
AI article guidelines prohibit AI-assisted promotional articles. Use DEV only
for a genuinely human-led technical case study, written and reviewed by the
author, after checking the current policy. See the linked primary sources in
the [channel research](PROMOTION_CHANNEL_RESEARCH.md).

## Measure adoption without vanity metrics

If the maintainer wants attribution, use separate query parameters per channel
and measure visits to the installation guide, release downloads, newcomer
questions, and whether someone can complete a fresh install. Do not infer
product-market fit from impressions or likes alone. The static product site
currently has no analytics or third-party tracking.
