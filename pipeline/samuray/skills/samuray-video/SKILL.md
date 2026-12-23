---
name: samuray-video
description: >
  This skill should be used when the user wants a samurai-narrated explainer Short: "samuray videosu yap", "Kaze anlatsın", "Musashi tarzı video", "samuray anlatıcı", "yeni samuray short", "samuray video konusu bul", "samuray hikayesi anlat", "make a samurai explainer video", "tell a samurai story", or asks to change a video made this way. Produces a finished 1080x1920 English video with an original ronin narrator, from topic to MP4.
metadata:
  version: "0.3.0"
---

# Samuray Video

Make one vertical explainer (English voice, 45-75 s) told by **Kaze**, an original wandering ronin: semi-realistic illustrated people (natural proportions, shaded faces, cloth folds) acting inside textured, cinematically lit 3D sets, with fast cuts and word-by-word captions. The user writes in Turkish: talk to them in Turkish, write narration, labels, titles in English, and give a Turkish translation of the script.

Two modes: an **explainer** (how or why something works) or a **story** (what happened to someone). For a story follow "Story mode" in `references/senaryo.md`, and show the turning point acted out where step 5 asks for the mechanism.

Read `references/senaryo.md` before writing the script and `references/sahne.md` before writing `video.json`.

## Rules
- Original work only. Reference channels inform pacing and technique; never copy their characters, script lines, shots or logo.
- Kaze is a fictional narrator in the spirit of Musashi, not Musashi himself. Never have him claim to be a real person.
- Every fact needs a source found in this session. Say "legend says" for legends. Drop what cannot be verified.
- No gore: show duels through poses, flashes and cuts, never wounds. Do not present ritual suicide as a topic, joke or spectacle.
- Never publish from this skill. Publishing goes through `samuray-yayinla`, after the user's approval.

## Workflow
**1. Topic.** Use the user's topic. If there is none, offer 5 ideas, each with an English title, the surprise in one line, and which sets suit it. Prefer topics where the obvious answer is wrong. Check past videos when they can be seen (Buffer posts, the channel) to avoid repeats.

**2. Research.** Search the web, prefer museums, universities and primary texts, and confirm the central claim in two sources.

**3. Script. Gate.** Write it to `references/senaryo.md`. Show the title, the English lines, a Turkish translation, the sources and any legend/uncertain points. Wait for approval, unless the user said to go straight through.

**4. Set up.** Run `bash scripts/setup.sh` from this skill's folder. It installs into `~/samuray` (about 350 MB, voice model included) and is safe to repeat. If a download is refused by the network, say which host was refused.

**5. Scenes.** Create `~/samuray/projects/<slug>/video.json` from `references/sahne.md`; `examples/video.json` is a working sample. Put topic-specific objects in `custom.js`. The thing being explained must be built and shown working, not only talked about.

**6. Voice.** `cd ~/samuray && python3 voice.py projects/<slug>`. It prints the length and line times. Outside 45-75 s: edit the text, not the speed.

**7. Stills. Gate for quality.** `node render.mjs projects/<slug> --stills` makes `stills/*.jpg`, one per shot, and `sheet.jpg`. Look at the sheet, then at full size any shot with a custom prop or a label. Check: the subject is recognizable; nothing important is cut off; captions and labels do not cover a face or each other; neighbouring shots differ in set, angle or size; no actor stands inside a prop. Fix and repeat. For motion, use `--stills 12.0,12.3,12.6`. Send the sheet to the user on their first video or when the look is new.

**8. Render.** `node render.mjs projects/<slug>` writes `out.mp4`. Expect roughly 13 seconds of rendering per second of video on two cores. For a long video use the longest allowed command time; if it is cut off, run the same command again and finished parts are reused.

**9. Check and deliver.** Confirm 1080x1920, sound present and the expected length with ffprobe; look at a few frames of the finished file. Send it named `<slug>.mp4` with the title. Claude cannot hear the result: say so once and ask the user to listen for mispronounced names. Respell a name phonetically in `text` only if needed (captions show the same text), or choose simpler wording. Then offer to publish.

## Changes
Text or voice: edit, then steps 6-8. Look only: steps 7-8. Keep Kaze's design in `actor.js` fixed so viewers recognize him; change it only when the user asks for a new look.
