# Video Editing Skills for Claude, Antigravity and Codex

**26 free, open-source skills that turn your AI coding agent into a video editor: clean the voice, cut retakes, build a full lecture, make Shorts and Reels, and add 20 motion effects.**

You say "add a spotlight on the definition at 0:42". Your agent picks the skill, runs the script and gives you the clip. Everything renders on your own computer with Python and ffmpeg.

![All 20 effects](docs/images/effects-overview.jpg)

Every picture here was rendered by the code in this repo, using drawn demo art. You put in your own slides and footage.

## The 20 effects

<table>
<tr><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/grid-dive/SKILL.md"><img src="docs/images/grid-dive.webp" alt="grid-dive effect preview"></a><br><b>01 /grid-dive</b><br><sub>Chapter change, &quot;let's go into part 2&quot;</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/title-orbit/SKILL.md"><img src="docs/images/title-orbit.webp" alt="title-orbit effect preview"></a><br><b>02 /title-orbit</b><br><sub>Channel name, episode title</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/magnifying-lens/SKILL.md"><img src="docs/images/magnifying-lens.webp" alt="magnifying-lens effect preview"></a><br><b>03 /magnifying-lens</b><br><sub>Quiz answer, a number in a chart, small UI text</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/portal/SKILL.md"><img src="docs/images/portal.webp" alt="portal effect preview"></a><br><b>04 /portal</b><br><sub>Moving from intro to a new world/topic</sub></td></tr>
<tr><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/clone-room/SKILL.md"><img src="docs/images/clone-room.webp" alt="clone-room effect preview"></a><br><b>05 /clone-room</b><br><sub>&quot;Everyone is using AI&quot;, many roles</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/infinite-zoom/SKILL.md"><img src="docs/images/infinite-zoom.webp" alt="infinite-zoom effect preview"></a><br><b>06 /infinite-zoom</b><br><sub>Hook, &quot;from zero&quot; loops</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/cube-spin/SKILL.md"><img src="docs/images/cube-spin.webp" alt="cube-spin effect preview"></a><br><b>07 /cube-spin</b><br><sub>Before/after, switching topics</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/liquid-glass/SKILL.md"><img src="docs/images/liquid-glass.webp" alt="liquid-glass effect preview"></a><br><b>08 /liquid-glass</b><br><sub>Lower thirds, captions, info cards</sub></td></tr>
<tr><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/screen-in-screen/SKILL.md"><img src="docs/images/screen-in-screen.webp" alt="screen-in-screen effect preview"></a><br><b>09 /screen-in-screen</b><br><sub>Demos, screen recordings, &quot;live demo&quot;</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/frame-break/SKILL.md"><img src="docs/images/frame-break.webp" alt="frame-break effect preview"></a><br><b>10 /frame-break</b><br><sub>Key reveal, a word or object leaping out</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/tile-tunnel/SKILL.md"><img src="docs/images/tile-tunnel.webp" alt="tile-tunnel effect preview"></a><br><b>11 /tile-tunnel</b><br><sub>Montage, timeline/roadmap</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/depth-ui/SKILL.md"><img src="docs/images/depth-ui.webp" alt="depth-ui effect preview"></a><br><b>12 /depth-ui</b><br><sub>Agenda, lists, roadmap cards</sub></td></tr>
<tr><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/vertigo/SKILL.md"><img src="docs/images/vertigo.webp" alt="vertigo effect preview"></a><br><b>13 /vertigo</b><br><sub>Dramatic realisation, &quot;but this was wrong&quot;</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/phone-fan/SKILL.md"><img src="docs/images/phone-fan.webp" alt="phone-fan effect preview"></a><br><b>14 /phone-fan</b><br><sub>Apps, social examples, multiple results</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/shatter/SKILL.md"><img src="docs/images/shatter.webp" alt="shatter effect preview"></a><br><b>15 /shatter</b><br><sub>Myth-busting (&quot;AI is magic&quot;), hard transition</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/spotlight/SKILL.md"><img src="docs/images/spotlight.webp" alt="spotlight effect preview"></a><br><b>16 /spotlight</b><br><sub>Definitions, the one line that matters</sub></td></tr>
<tr><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/pull-back-reveal/SKILL.md"><img src="docs/images/pull-back-reveal.webp" alt="pull-back-reveal effect preview"></a><br><b>17 /pull-back-reveal</b><br><sub>Video opening, revealing the full picture</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/ribbon-wrap/SKILL.md"><img src="docs/images/ribbon-wrap.webp" alt="ribbon-wrap effect preview"></a><br><b>18 /ribbon-wrap</b><br><sub>Series name, repeated keyword</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/zoom-through/SKILL.md"><img src="docs/images/zoom-through.webp" alt="zoom-through effect preview"></a><br><b>19 /zoom-through</b><br><sub>Hook to content, chapter transition</sub></td><td width="25%" valign="top"><a href="plugins/arslan-video-editing/skills/head-pop-out/SKILL.md"><img src="docs/images/head-pop-out.webp" alt="head-pop-out effect preview"></a><br><b>20 /head-pop-out</b><br><sub>Emphasis moments, chapter starts</sub></td></tr>
</table>

They work in 16:9, 9:16 and square:

![Effects in 9:16 for Shorts and Reels](docs/images/shorts-overview.jpg)

## The editing skills

| Skill | What it does |
|---|---|
| [`/lecture-edit`](plugins/arslan-video-editing/skills/lecture-edit/SKILL.md) | Raw camera clips + HTML slides become a finished 1080p lecture: synced slides, blurred room, chapters, quiz countdown, side panel |
| [`/voice-clean`](plugins/arslan-video-editing/skills/voice-clean/SKILL.md) | Removes noise, evens out the voice, sets loudness to -16 LUFS (-14 for Shorts) |
| [`/camera-polish`](plugins/arslan-video-editing/skills/camera-polish/SKILL.md) | Blurs the room, brightens the face, crops to a clean card |
| [`/retake-cut`](plugins/arslan-video-editing/skills/retake-cut/SKILL.md) | Finds retakes and long gaps, shows you the list, cuts only what you confirm |
| [`/shorts-edit`](plugins/arslan-video-editing/skills/shorts-edit/SKILL.md) | Guides your agent through a 9:16 Short or Reel with captions, SRT and a caption pack |
| [`/video-effects-20`](plugins/arslan-video-editing/skills/video-effects-20/SKILL.md) | The effects library and the rules for using it well |

### What `/lecture-edit` makes

| Intro | Definition | Quiz |
|---|---|---|
| ![Lecture intro](docs/images/lecture-intro.jpg) | ![Definition with spotlight](docs/images/lecture-definition.jpg) | ![Quiz answer with lens](docs/images/lecture-quiz.jpg) |

## Install

### Claude Code

```
/plugin marketplace add arslanahmedbhutto/video-editing-skills
/plugin install arslan-video-editing@arslan-core-ai
```

### Codex

```
git clone https://github.com/arslanahmedbhutto/video-editing-skills.git
cd video-editing-skills
python install.py codex
```

This copies the skills to `~/.agents/skills`. In Codex, type `$` to pick a skill, or just describe the edit.

### Antigravity

```
git clone https://github.com/arslanahmedbhutto/video-editing-skills.git
cd video-editing-skills
python install.py antigravity
```

This copies the skills to `~/.gemini/config/skills`. Type `/grid-dive`, or just describe the edit.

For one project only (Codex and Antigravity): `python install.py project --dir path/to/project`.

### What you need

| For | Install |
|---|---|
| Effects | Python 3.10+, [ffmpeg](https://ffmpeg.org/download.html), `pip install numpy pillow` |
| Video files as input | `pip install av` |
| Cutting the speaker out of real footage | `pip install onnxruntime`, and save [u2netp.onnx](https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx) (4.4 MB) in a `.u2net` folder in your home folder |
| `/lecture-edit` | all of `requirements.txt`, Node.js, Edge or Chrome |

## Use it

Ask your agent:

- "Use grid-dive to go from slide3.png to slide4.png."
- "Put a liquid-glass title on clip.mp4 at 12 seconds that says Machine Learning."
- "Clean the voice in this recording."
- "Find the retakes in my clips and show me the list."

Or run an effect yourself, no AI needed:

```
python plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py portal --a scene1.png --b scene2.png --out portal.mp4
python plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py head-pop-out --person talking.mp4 --person-start 15 --size 1080x1920 --out pop.mp4
python plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py --help
```

Leave out the files to see the demo art. [`examples/mini-lecture`](examples/mini-lecture) has a sample slide deck and `project.json` for `/lecture-edit`.

**Good to know**

- Effect clips have no sound. They go over your original audio.
- Lectures render slowly: plan 10 to 15 minutes per finished minute on a 4-core PC. Check the stills first.
- Speaker cut-outs are best with one person and a plain background.
- Built and tested on Windows. Every effect is also checked on Linux by GitHub Actions. Mac is not tested yet, so reports are welcome.

## Contribute

This project is open source and everyone can help: new effects, fixes, docs or ideas. Read [CONTRIBUTING.md](CONTRIBUTING.md), then [open an issue](https://github.com/arslanahmedbhutto/video-editing-skills/issues) or send a pull request.

## Licence

[MIT](LICENSE): free to use, change and share, also for paid work. The noise model has its own licence, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Made by [Arslan Core AI](https://www.youtube.com/@ArslanCoreAI).
