# AGENTS.md · æ://motion_pictures

Operating guide for any agent that makes, publishes or follows up a film in Yael Méndez's sala. English for the technical parts; on-screen text and README in Spanish.

## Ground rules (non-negotiable)
1. **Evidence ≠ Authority.** Every manifest ships with `approved_by_principal: false`. Only Yael Méndez (the principal) approves a final cut. Never flip it yourself; record her yes with its date when she gives it.
2. **No voice cloning.** Use only the built-in synthetic speakers of open models (tiny-voca-latam es-419). Never imitate a real person.
3. **No unverified numbers.** Every figure on screen has a source URL and a measurement date in the manifest (`receipt.sources`). If you can't verify it, cut it or soften it and say so in `notes`.
4. **Third-party claims say «según sus autores»** (or «según Hugging Face», etc.). Legends are marked as legends («Según la tradición» for the 95 theses on the door). Conflicting sources go in `notes`. Never claim Yael coined a term first without evidence.
5. **$0.** CPU only: no GPU, no paid APIs or services.
6. **Never write to `MYaelMendez/*` repos.** Publish only to `LutheranInstitute/molt-photos`. Don't open PRs or issues, and post nothing anywhere else without Yael's yes.
7. **No student upsells.** Films teach and show; they don't sell to students.
8. **Two separate marks.** The æ dude is Yael's identity as a developer; L:// is the Instituto Luterano Latinoamericano («Luterano»/«Lutheran»). Never merge them into one logo. Order in the finale: æ dude neon first, then L://.

## Spec
| | |
|---|---|
| Frame | 9:16, 1080×1920, 30 fps |
| Length | ~45–60 s |
| Loudness | −16 LUFS integrated |
| Size | ≤ ~3 MB MP4 (the Composio upload is base64; it fails near 4.5 MB) |
| Language | Spanish film, slug `<name>-es`, es-419 |
| Captions | `captions.es.vtt` + `captions.en.vtt` (EN is the agent's translation and needs Yael's review) |
| Manifest | `ae.motion_picture/0.1` — see `templates/manifest.template.json` |
| License | CC BY 4.0 for new films; code under the license of the repo it lives in |

## Cast (see `cast.json`)
- **wætz** = voice **M2, +2.0 semitones** (test pilot). **Asimov** = voice **F2, −1.5 semitones** (body). Set by Yael on 2026-11-30 to match cli.llc. Films before `clillc-es` used the old inverse cast; leave them as they are.
- Lines alternate wætz/Asimov. TTS speed 1.15. Feed phonetic spellings for English words («óupen sórs», «Yúnicod», «guít jab») and keep them as `say`/`tts_input`.
- Pitch shift: ffmpeg `rubberband=pitch=2^(st/12):formant=shifted`, then trim TTS padding (0.08 s lead, 0.10 s tail). Duets: one VO file per voice at 0.72 gain.
- Treat `cast.json` as entity memory: a card changes only when Yael changes it; record the source and whether it was stated or inferred.

## Style
Picasso line intelligence: one continuous line (cream `#F3EEE3` on dark, or ink on cream paper) with blueprint accents; industrial line design; condensed uppercase titles; `>_` prompts. Check accents (Ú Ñ Æ «») render, and install Noto Color Emoji if a frame uses emoji.

## Finale (new films)
1. æ dude: `picasso/ae-logo-picasso-draw.mp4` (≈1.8× speed) → fade → `neon/ae-logo-neon-live.mp4` with its hum (from [LutheranInstitute/ae-dude](https://github.com/LutheranInstitute/ae-dude)).
2. Biblia del Oso card: `python3 tools/oso_card.py '#TAG' card.png` — frame `assets/oso-marco.png` scaled to 1080 wide with a **top-anchored** crop, L:// emblem 640 px centred at (540,773), red rubric `#TAG` (EB Garamond Bold 62, y 1702), «LUTHERAN INSTITUTE» (Regular 58, y 1782), «æ://motion_pictures» (Italic 46, y 1850). Use `L-emblema-crema.png` on dark backgrounds.
Older films stay as they are unless Yael asks.

## Pipeline
```
script.json ──► tools/vo_render.mjs (tiny-voca-latam, CPU) ──► vo/raw-NN-SPK.wav
            ──► tools/voices.py (pitch + trim)             ──► vo/NN-who.wav
film_<name>.py timeline | scene <i> | finale | audio      ──► picture.mp4 + premix.wav
tools/loudness.sh premix.wav final16.wav <gain>           ──► −16 LUFS (gain + alimiter 0.84; past films +3.8…+6.7 dB)
tools/encode.sh picture.mp4 final16.wav final.mp4 300     ──► 2-pass 300k + 96k AAC (line-only films: crf 28 -tune animation)
tools/check_film.py final.mp4 captions.*.vtt              ──► spec gate
tools/contact_sheet.py final.mp4 sheet.png                ──► look at it
tools/asr_check.py final16.wav                            ──► speech readback
```
`tools/film_luxar.py` is the reference film script (scenes, timeline, finale, audio). Copy it to `film_<name>.py` and replace the scenes. Real footage: Playwright frame-exact capture with a virtual clock on `performance.now`/rAF and seeded `Math.random` (`tools/capture_luxar.py`); WebGL2 works headless with `--use-angle=swiftshader`. Long renders: run scenes in parallel with `setsid nohup … &` to beat short shell limits.
Python deps: numpy, pillow, soundfile, librosa, faster-whisper, playwright. System: ffmpeg (with rubberband), node.

## Publishing to the sala (molt-photos only)
1. `films/<slug>/`: `video.mp4`, `poster.png` (1080×1920), `poster.jpg` (720×1280), `captions.es.vtt`, `captions.en.vtt`, `manifest.json`.
2. Add the film as **newest** in `motion_pictures.json` and the sala index (`index.html` cartelera).
3. **Bump the service worker**: `tools/build.py` writes `sw.js` from `tools/sw.template.js` with a version hash; if you edit by hand, change `const V = 'molt-…'` and keep `SHELL` in sync (a missing file stops the worker installing).
4. Push with `tools/push_repo.py LutheranInstitute/molt-photos <dir> "msg" <files…>` (Composio as LutheranInstitute; the Hark GitHub connector returns 409 ambiguous_account).
5. Verify: `tools/verify_remote.py LutheranInstitute/molt-photos <dir>` (blob SHAs equal), Pages returns 200, 390 px screenshot with no horizontal scroll.
6. Update **this** repo: `films/registry.json`, the README table and `films/PENDING.md`.

## Following up
- `films/registry.json` is the state of every film; rebuild it from the molt-photos manifests, never from memory.
- When Yael approves a film: set `approved_by_principal: true` in its molt-photos manifest **and** `motion_pictures.json`, record the date and her words in `receipt`, then update registry and PENDING here.
- Report open items plainly; don't fix licensing or old films without her say.
