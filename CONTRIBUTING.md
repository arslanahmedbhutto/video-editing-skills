# Contributing

Everyone is welcome: new effects, fixes, docs, translations. Small pull requests are easiest to review.

1. Fork the repo and create a branch.
2. Make your change and test it (below).
3. Open a pull request with a before/after picture if it changes how something looks.

For a bigger idea, open an issue first so we can agree on it.

## Add an effect

1. In `plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py`, write
   `def my_effect(s, k):`. `s` is the scene (`s.a`, `s.b`, `s.person`, `s.text`, `s.W`, `s.H`),
   `k` runs from 0 to 1, and it returns one PIL image. Multiply pixel sizes by `s.U` so it fits every size.
2. Add it to `EFFECTS` with its length and best still.
3. Copy a small skill folder such as `skills/spotlight`, rename it, and edit its `SKILL.md`.
4. Add a row to the table in `skills/video-effects-20/SKILL.md` and to the README.
5. Run `python tools/make_gallery.py` to update the pictures.

## Test

```
pip install -r requirements.txt
python plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py my-effect --still .5 --out check.png
python plugins/arslan-video-editing/skills/video-effects-20/scripts/effects.py my-effect --size 1080x1920 --out check.mp4
```

GitHub also renders every effect on each pull request.

## Rules

- Only add files you made or may share. Name the source and licence in `THIRD_PARTY_NOTICES.md`.
- No private footage, faces without consent, API keys, or paths from your computer.
- Effects must not be presented as real results: no fake numbers, reviews or app screens.
- Be kind. By contributing you agree that your work is shared under the MIT licence.
