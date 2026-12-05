# Muse UGC Skills

[中文](README.md) | English

A set of Agent Skills for making realistic AI UGC videos with Muse. Install them, tell your Agent "I want to make a UGC video", and it walks you from the voiceover script all the way to the finished cut, one step at a time.

Works for product ads, growing a social account, promoting an app, or brand content. Every step can be done by hand in a web browser with no API setup. Switch to the automated route once you are comfortable.

Companion article (in Chinese): "Make realistic AI UGC videos with Muse for free: the full workflow + open-source Skills", posted on X by [@0xEcho99](https://x.com/0xEcho99).

> The Skill files are written in Chinese. Agents such as Claude Code and Codex read them without trouble and will talk to you in your own language.

## What's inside

| Part | What it is |
|---|---|
| Guided workflow Skill (`skills/muse-ugc-video`) | One setup step, then 7 steps. At each step it tells you what it is about to do and what it needs from you, shows you the result, and moves on only after you approve. Close it halfway and it picks up where you left off next time |
| Pitfall checklist | Problems I ran into while making real videos, written as rules spread across the steps. The Agent checks against them before generating anything. Currently focused on "one person filming a phone selfie indoors while holding a product". It will keep growing |
| Review calibration | Every piece of feedback you give becomes a rule. Once a step goes two videos in a row without a new rule, the Agent reviews that step on its own |
| Prompt templates | Four English templates: adjusting the master portrait, first frames, talking-head (A-roll) video, and B-roll video |
| Reverse-prompt Skill (`skills/photo-reverse-prompt`) | Send a real photo and get back an English image prompt that recreates it |
| Image, video and review scripts | Generate images with Nano Banana Pro; submit several video clips to Muse at once and download them automatically; pull frames from each clip and lay them next to the master portrait and product shot for comparison |
| muse2api concurrency patch (`muse2api-patch`) | Lets a single Muse account generate several clips at the same time. Deployment config included |

Editing goes to the official Skill of the open-source [Hypit](https://github.com/hypit-ai/hypit), or you can follow the edit list the Agent writes and cut it by hand in CapCut.

## The 7 steps

| Step | What happens | Who leads |
|---|---|---|
| Setup | Choose manual or automated, create the project folder | Agent |
| 1 | Voiceover script: what to say, who it is for, how it is structured | You, with the Agent guiding and reviewing |
| 2 | Find a real photo as a reference and reverse it into a prompt | Agent |
| 3 | Generate the master portrait. Every shot's person comes from it | Agent |
| 4 | Shot list: break the video into individual shots | You, with the Agent guiding and reviewing |
| 5 | Make a first frame for each clip from the shot list | Agent |
| 6 | Generate the clips in Muse and review them one by one | Agent |
| 7 | Edit into the final video | Agent |

You decide what gets said. The Agent handles making it look like a real person filmed it.

## Install

One command with the [skills](https://github.com/vercel-labs/skills) CLI (works with Claude Code, Codex and other Agents):

```bash
npx skills add Frio99/muse-ugc-skills -g
```

Or copy the two folders under `skills/` into your Agent's skills directory by hand. For Claude Code that is `~/.claude/skills/`.

## What you need

**Manual (default)**:

- Access to Nano Banana Pro in the Gemini web app or mobile app (usage limits apply)
- A Muse account
- A video editor, such as CapCut
- `ffmpeg` is recommended, the review sheets need it

**Automated (advanced)**. Set up only what you need. The Agent walks you through it in the setup step:

- **Images**: a Gemini API key from Google AI Studio. Nano Banana Pro gave me the best results. Any other image model that supports editing with a reference image also works: change `GEMINI_IMAGE_MODEL`. To use another endpoint that follows the Gemini API format, change `GEMINI_BASE_URL`.
- **Video**: Docker + [muse2api](https://github.com/czg86389-hub/muse2api). Deployment steps and the concurrency patch are in `muse2api-patch/`.
- **Editing**: Node.js 22.15 or later + Hypit.

Keep all keys in `~/.muse-ugc/.env` on your own computer. Do not paste them into a chat and do not commit them to any repository.

## Credits

- [muse2api](https://github.com/czg86389-hub/muse2api): wraps the Muse web app as an API. MIT licensed, copyright belongs to the original author.
- [Hypit](https://github.com/hypit-ai/hypit): edit video by writing a document, with edit points tied to the spoken words.

## Notes

I am still using and refining this workflow, and video models change fast.

The pitfall checklist comes from real tests and covers a limited range of scenes. If you make outdoor, multi-person, pet, non-English or app-demo videos and hit a problem the checklist does not cover, please open an Issue or PR. Describe what happened, which step it showed up in, and how you fixed it. I will merge it once I have verified it. Better prompts and better methods are welcome too.

## License

MIT
