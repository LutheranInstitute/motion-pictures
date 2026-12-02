#!/usr/bin/env python3
# æ://motion_pictures · molt.photos — static builder (GPL-3.0-or-later)
# Generates manifests, WebVTT captions, film pages, the sala and the index from the data below.
# Usage: python3 tools/build.py   (run from the repo root; needs ffprobe)
import hashlib, html, json, pathlib, subprocess
import os  # fork-safe: AE_WORK = carpeta de taller (ver tools/README.md)
WORK = os.environ.get("AE_WORK", str(pathlib.Path.home() / "ae-work"))

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/LutheranInstitute/molt-photos"
CREATED = "2026-11-29"

VOICES = {
    "F2-en": {"character": "waetz", "voice": "F2", "nickname": "nous girl", "language": "en",
              "model": "tiny-voca (4.5M params, English)", "model_url": "https://huggingface.co/n4ze3m/tiny-voca",
              "short": "tiny-voca EN", "short_license": "Apache-2.0", "model_license": "Apache-2.0", "runtime": "on-device (onnxruntime-web) via aeee-lab voice.html"},
    "M2-en": {"character": "asimov", "voice": "M2", "nickname": "hermes-agent", "language": "en",
              "model": "tiny-voca (4.5M params, English)", "model_url": "https://huggingface.co/n4ze3m/tiny-voca",
              "short": "tiny-voca EN", "short_license": "Apache-2.0", "model_license": "Apache-2.0", "runtime": "on-device (onnxruntime-web) via aeee-lab voice.html"},
    "F2-es": {"character": "waetz", "voice": "F2", "language": "es-419",
              "model": "tiny-voca-latam (tiny-voca-es + LATAM pronunciation map)",
              "model_url": "https://github.com/LutheranInstitute/tiny-voca-latam",
              "model_license": "GPL-3.0-or-later (code/demo); underlying tiny-voca-es model Apache-2.0",
              "short": "tiny-voca-latam es-419", "short_license": "GPL-3.0 · modelo base Apache-2.0"},
    "M2-es": {"character": "asimov", "voice": "M2", "language": "es-419",
              "model": "tiny-voca-latam (tiny-voca-es + LATAM pronunciation map)",
              "model_url": "https://github.com/LutheranInstitute/tiny-voca-latam",
              "model_license": "GPL-3.0-or-later (code/demo); underlying tiny-voca-es model Apache-2.0",
              "short": "tiny-voca-latam es-419", "short_license": "GPL-3.0 · modelo base Apache-2.0"},
}
NAMES = {"waetz": "wætz", "asimov": "Asimov", "nous": "nous girl", "hermes": "hermes-agent", "menlo": "menlo-research", "duo": "wætz + Asimov"}
def nm(c): return NAMES.get(c, c)
VOICE_NOTE = ("Built-in synthetic speakers of open models. No person's voice was cloned. "
              "Consent records of the upstream training speakers were not re-verified for this release.")

ES1 = ["¿Qué onda? Tengo una idea.", "Yo propongo un plan. Tú decides.", "Hagamos un mundo.",
       "Un bloque a la vez.", "Esto es para ti.", "Intención. Construcción. Contribución."]
EN1 = ["What's up? I have an idea.", "I propose a plan. You decide.", "Let's build a world.",
       "One block at a time.", "This one is for you.", "Intent. Build. Contribution."]
SPK1 = ["F2", "M2", "F2", "M2", "F2", "M2"]
# start times: ES given by the brief and confirmed by cross-correlating each VO clip against the MP4 audio;
# EN measured the same way. Ends = start + VO clip length.
ES1_T = [(1.2, 2.86), (6.0, 3.11), (11.0, 1.72), (13.0, 1.65), (16.2, 1.74), (20.1, 3.2)]
EN1_T = [(1.2, 2.13), (6.0, 2.15), (11.0, 1.39), (13.0, 1.42), (16.2, 1.31), (20.6, 2.26)]
TVL_ES = ["Este es nuestro laboratorio de voz.", "Primero, el consentimiento.", "Luego, grabas frase por frase.",
          "Todo se queda en tu dispositivo.", "Exportas un zip con licencia abierta.",
          "Y lo entrenas gratis en Kaggle.", "Graba. Entrena. Publica."]
TVL_EN = ["This is our voice lab.", "First, consent.", "Then you record phrase by phrase.",
          "Everything stays on your device.", "You export a zip with an open license.",
          "And you train it for free on Kaggle.", "Record. Train. Publish."]
TVL_T = [(0.9, 2.78), (6.1, 2.15), (14.4, 2.69), (18.4, 2.21), (22.81, 2.93), (32.01, 2.2), (41.11, 3.23)]
TVL_SPK = ["F2", "M2", "F2", "M2", "F2", "M2", "F2"]

ASIMOV_SRC = {"what": "Asimov 1 humanoid (character renders of unmodified CAD)", "credit": "Asimov 1 © Menlo Research",
              "license": "CERN-OHL-S-2.0", "url": "https://github.com/menloresearch/asimov-1"}
WAETZ_SRC = {"what": "wætz character (canon sheet, jade)", "credit": "Yael Méndez / L:// LAB",
             "license": "pending Yael's decision", "url": None}

def lines(texts, times, spk, lang, tr_texts=None, tr_lang=None, note=None):
    out = []
    for i, (t, (s, d)) in enumerate(zip(texts, times)):
        ln = {"n": i + 1, "start": s, "end": round(s + d, 2), "speaker": spk[i],
              "character": "waetz" if spk[i] == "F2" else "asimov", "text": {lang: t}}
        if tr_texts: ln["text"][tr_lang] = tr_texts[i]
        out.append(ln)
    return out

FILMS = [
    {"slug": "waetz-asimov-01-es", "title": "wætz & Asimov · 01", "title_alt": "¿Qué onda? Tengo una idea.",
     "language": "es-419", "src": WORK + "/film/waetz-asimov-demo-es-voz.mp4",
     "cast": [{"id": "waetz", "credit": "wætz", "voice": "F2-es"}, {"id": "asimov", "credit": "Asimov", "voice": "M2-es"}],
     "voices": ["F2-es", "M2-es"],
     "script": lines(ES1, ES1_T, SPK1, "es", EN1, "en"),
     "script_note": "Spoken lines (VO). On-screen titles burned into the picture differ slightly (e.g. '¿Wætz up?', 'Asimov propone. Tú decides.'). English caption track uses the parallel EN film's lines at the Spanish timings.",
     "sources": [WAETZ_SRC, ASIMOV_SRC,
                 {"what": "four illustrated workshop stills (film-s1..s4)", "credit": "origin not recorded in this release", "license": "unknown"},
                 {"what": "music: original procedural score (Am-F-C-G-Am, 96 bpm), synthesized in Python", "credit": "L:// LAB", "license": "CC BY-SA 4.0 (pending)"}],
     "molt": ["🛬 brief: wætz tiene la idea, Asimov propone el plan", "💧 voz: tiny-voca-latam es-419 F2/M2, en el dispositivo",
              "🦞 muda: 4 planos + tarjeta final, 24 fps, 720×1280", "🧶 tejido: voz sobre partitura con ducking", "📟 recibo: este manifiesto"]},
    {"slug": "waetz-asimov-01-en", "title": "wætz & Asimov · 01 (EN)", "title_alt": "What's up? I have an idea.",
     "language": "en", "src": WORK + "/film/waetz-asimov-demo-en-voice.mp4",
     "cast": [{"id": "waetz", "credit": "wætz", "voice": "F2-en"}, {"id": "asimov", "credit": "Asimov", "voice": "M2-en"}],
     "voices": ["F2-en", "M2-en"],
     "script": lines(EN1, EN1_T, SPK1, "en", ES1, "es"),
     "script_note": "Spoken lines from the VO render script (film/vo_render.py); start times measured by cross-correlating each VO clip against the MP4 audio. On-screen titles differ (e.g. 'Wætz up?', 'Asimov proposes. You decide.'). Spanish caption track uses the parallel ES film's lines at these timings.",
     "sources": [WAETZ_SRC, ASIMOV_SRC,
                 {"what": "four illustrated workshop stills (film-s1..s4)", "credit": "origin not recorded in this release", "license": "unknown"},
                 {"what": "music: original procedural score (Am-F-C-G-Am, 96 bpm), synthesized in Python", "credit": "L:// LAB", "license": "CC BY-SA 4.0 (pending)"}],
     "molt": ["🛬 brief: wætz has the idea, Asimov proposes the plan", "💧 voice: tiny-voca EN F2 'nous girl' / M2 'hermes-agent', on-device",
              "🦞 molt: 4 shots + end card, 24 fps, 720×1280", "🧶 weave: VO over score with ducking", "📟 receipt: this manifest"]},
    {"slug": "laboratorio-de-voz-es", "title": "Laboratorio de voz abierto", "title_alt": "tiny-voca-latam · graba, entrena, publica",
     "language": "es-419", "src": WORK + "/film/tvl-lab-demo-es-web.mp4",
     "derived_from": {"file": "tvl-lab-demo-es.mp4", "sha256": "680f35f35bccc2b5e9eccb1d7729ac3fc7e954b54419dd9da3420df1b19aa9dc", "bytes": 3582360,
                      "change": "delivery remux: picture stream copied bit-for-bit (H.264 1080x1920 30 fps); audio re-encoded AAC 163 kbps -> 128 kbps 48 kHz so the file fits the 4.5 MB upload limit of the publishing connector"},
     "cast": [{"id": "waetz", "credit": "voz de wætz (narración)", "voice": "F2-es"},
              {"id": "asimov", "credit": "voz de Asimov (narración)", "voice": "M2-es"}],
     "cast_note": "voces de wætz y Asimov (narración; los personajes no aparecen en pantalla)",
     "voices": ["F2-es", "M2-es"],
     "script": lines(TVL_ES, TVL_T, TVL_SPK, "es", TVL_EN, "en"),
     "script_note": "Script from film/tvl/film_tvl.py (VOTXT + scene timings), confirmed against the MP4 audio. English track is a translation by Hark, pending Yael's review.",
     "sources": [{"what": "screen capture of the tiny-voca-latam voice lab (lab/grabar) recording a 3-take demo session", "credit": "LutheranInstitute/tiny-voca-latam",
                  "license": "GPL-3.0-or-later", "url": "https://lutheraninstitute.github.io/tiny-voca-latam/lab/grabar/"},
                 {"what": "Kaggle training notebook card (tiny-voca-latam-train.ipynb)", "credit": "LutheranInstitute/tiny-voca-latam", "license": "GPL-3.0-or-later"},
                 {"what": "music: original procedural score, synthesized in Python", "credit": "L:// LAB", "license": "CC BY-SA 4.0 (pending)"}],
     "molt": ["🛬 brief: mostrar el laboratorio de voz de punta a punta", "💧 voz: tiny-voca-latam es-419 F2/M2",
              "🦞 muda: 6 escenas, 30 fps, 1080×1920, captura real del laboratorio", "🧶 tejido: voz + partitura, loudnorm −16 LUFS", "📟 recibo: este manifiesto"]},
]


# ---------- #opensourcesince1517 (es-419) · tools/film_1517.py ----------
OSW_DIR = WORK + "/film/osw1517"
_OSW = json.load(open(OSW_DIR + "/script.json"))
_OSW_T = {"1": 0.6, "2": 3.727, "3": 8.112, "4": 12.849, "5": 16.685, "6": 22.633, "7": 25.931, "8": 28.956, "9": 32.424,
          "10": 38.596, "11": 41.307, "12": 46.716, "13": 55.243}   # = film_1517.py timeline (VO start, s)
def _wavdur(n, spk):
    import wave
    w = wave.open(f"{OSW_DIR}/vo/{n:02d}-{spk}.wav"); return round(w.getnframes() / w.getframerate(), 2)
OSW_SCRIPT = [{"n": l["n"], "start": _OSW_T[str(l["n"])], "end": round(_OSW_T[str(l["n"])] + _wavdur(l["n"], l["spk"]), 2),
               "speaker": l["spk"], "character": "waetz" if l["spk"] == "F2" else "asimov",
               "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _OSW]
OSW_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
           "decision": "CC BY 4.0 elegida por Yael Méndez (principal): «más libre». Solo esta película; las demás de la sala siguen como están.",
           "attribution": "#opensourcesince1517 · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
           "code": "GPL-3.0-or-later (tools/build.py, tools/film_1517.py)",
           "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
           "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute"}
FILMS.insert(0, {
    "slug": "opensourcesince1517-es", "title": "#opensourcesince1517", "title_alt": "De 95 tesis en una puerta a una licencia que suma libertades",
    "language": "es-419", "src": OSW_DIR + "/final.mp4", "created": "2026-11-30", "license": OSW_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración)", "voice": "F2-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración)", "voice": "M2-es"}],
    "cast_note": "voces de wætz y Asimov (narración; los personajes no aparecen en pantalla)",
    "voices": ["F2-es", "M2-es"], "script": OSW_SCRIPT,
    "script_note": ("Narración alternada wætz (F2) / Asimov (M2), tiny-voca-latam es-419 a velocidad 1.10, renderizada en CPU (tools/render.mjs). "
                    "tts_input es lo que leyó el sintetizador (respellings fonéticos como «óupen sórs», «Yúnicod»); text.es es el subtítulo. "
                    "Las frases entre «» son palabras de Yael Méndez. La traducción EN es de Hark, pendiente de revisión de Yael. "
                    "No se afirma que Yael haya acuñado la palabra «opensourceware» (hay usos previos, p. ej. opensourceware.net en 2002); "
                    "la fecha del primer post de Yael está pendiente de investigación y no se incluye."),
    "sources": [
        {"what": "1517: 95 tesis de Lutero, Wittenberg, 31 oct 1517; la clavada en la puerta de la iglesia del castillo es tradición; la imprenta las difundió por Alemania en pocas semanas",
         "credit": "Encyclopaedia Britannica, «Ninety-five Theses»", "license": "cita factual", "url": "https://www.britannica.com/event/Ninety-five-Theses"},
        {"what": "1998: la etiqueta «open source» nace en una sesión de estrategia el 3 feb 1998 en Palo Alto; la propuso Christine Peterson",
         "credit": "Open Source Initiative, «History of the OSI»", "license": "CC BY 4.0", "url": "https://opensource.org/history"},
        {"what": "relato de primera mano de Christine Peterson (ubica la reunión clave el 5 feb 1998 en VA Research; la película sigue la fecha de la OSI y lo anota aquí)",
         "credit": "Christine Peterson, «How I coined the term 'open source'», opensource.com, 2018", "license": "CC BY-SA 4.0", "url": "https://opensource.com/article/18/2/coining-term-open-source-software"},
        {"what": "Unicode: un carácter codificado no se mueve ni se quita (estabilidad); æ = U+00E6",
         "credit": "Unicode Consortium, Character Encoding Stability Policies", "license": "cita factual", "url": "https://www.unicode.org/policies/stability_policy.html"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "citas «Mi naturaleza es #opensourceware» y «Quiero ser el Unicode de #opensourceware»", "credit": "Yael Méndez", "license": "CC BY 4.0 (con la película)"},
        {"what": "música: coral procedural original en Re (D-G-A-D-Bm-G-A-D, 72 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "dibujo de línea, tipografía y animación (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_1517.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 F2", "Asimov · tiny-voca-latam es-419 M2"],
                "ae_dude": "æ dude · Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: de 1517 a #opensourceware, con cuidado en los hechos", "💧 voz: tiny-voca-latam es-419 F2/M2, en CPU",
             "🦞 muda: 5 escenas de línea + æ dude (línea → neón), 30 fps, 1080×1920", "🧶 tejido: voz + coral con ducking + zumbido neón, loudnorm −16 LUFS",
             "📟 recibo: este manifiesto"]})

# ---------- #CLI🍊LLC (es-419) · tools/film_clillc.py ----------
CLI_DIR = WORK + "/film/clillc-es"
_CLI = json.load(open(CLI_DIR + "/script.json"))
_CLI_T = {"1": 0.6, "2": 2.713, "3": 7.726, "4": 14.776, "5": 19.076, "6": 23.107, "7": 28.664, "8": 32.151, "9": 37.219,
          "10": 41.795, "11": 48.431, "12": 55.326}   # = film_clillc.py timeline (VO start, s)
def _wavdur2(n, spk):
    import wave
    w = wave.open(f"{CLI_DIR}/vo/{n:02d}-{spk}.wav"); return round(w.getnframes() / w.getframerate(), 2)
CLI_SCRIPT = [{"n": l["n"], "start": _CLI_T[str(l["n"])], "end": round(_CLI_T[str(l["n"])] + _wavdur2(l["n"], l["spk"]), 2),
               "speaker": l["spk"], "character": "waetz" if l["spk"] == "F2" else "asimov",
               "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _CLI]
CLI_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
           "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
           "attribution": "#CLI🍊LLC · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
           "code": "GPL-3.0-or-later (tools/build.py, tools/film_clillc.py)",
           "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
           "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute"}
FILMS.insert(0, {
    "slug": "clillc-es", "title": "#CLI🍊LLC", "title_alt": "One person company: un dueño, muchos agentes, cada afirmación con recibo",
    "language": "es-419", "src": CLI_DIR + "/final.mp4", "created": "2026-11-30", "license": CLI_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración)", "voice": "F2-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración)", "voice": "M2-es"}],
    "cast_note": "voces de wætz y Asimov (narración; los personajes no aparecen en pantalla)",
    "voices": ["F2-es", "M2-es"], "script": CLI_SCRIPT,
    "script_note": ("Narración alternada wætz (F2) / Asimov (M2), tiny-voca-latam es-419 a velocidad 1.15, renderizada en CPU (tools/render.mjs). "
                    "tts_input es lo que leyó el sintetizador (respellings fonéticos como «Uán pérson cómpani», «estéit punto yéison», «Nérchurin Lítel Láivs»); text.es es el subtítulo. "
                    "Las frases salen de cli.llc (traducidas al español por Hark) y de zacapa.ai. La traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Los números en pantalla (425 superficies, 52 en el atlas, 3 películas, 11 599 240 bytes) se leyeron de estate.json (generado el 2026-11-23); las frecuencias de las cinco voces, de cli.llc. "
                    "No se afirma nada sobre ingresos ni sobre la constitución legal de la LLC."),
    "notes": {"cast_conflict": ("cli.llc lista a wætz como M2 (+2.0, test pilot) y a asimov-agent como F2 (−1.5, body), al revés del elenco de esta sala "
                                "(wætz = F2, Asimov = M2). Esta película mantiene el elenco de la sala; queda pendiente de Yael."),
              "orange": "El 🍊 de #CLI🍊LLC está dibujado a mano en línea (no se usó fuente de emoji) en el cuadro; en texto se usa el emoji.",
              "zacapa": "zacapa.ai en vivo desde el 30 nov 2026 (repo LutheranInstitute/zacapa-ai)."},
    "sources": [
        {"what": "cli.llc (301 → myaelmendez.github.io): «One person company. One owner, many agents — every claim receipted»; la puerta «cli.llc://æ → >_æ:// resolves all our domains»; la regla de estate.json («Nothing is typed. Nothing is frozen.»); white-label («æ is Yæl's, so nothing defaults to it»; fork the repo and rebuild); cinco voces; cadena mp4:// de diez eslabones («The machine gate measures pixels. The human gate judges rightness.»)",
         "credit": "Yæl Méndez · MYaelMendez/MYaelMendez.github.io", "license": "cita (leído 2026-11-30)", "url": "https://cli.llc"},
        {"what": "conteos en pantalla: counts.surfaces 425, atlas_count 52, counts.films 3, counts.bytes 11599240 (generated 2026-11-23, agents/estate_index.py)",
         "credit": "estate.json", "license": "dato del repositorio", "url": "https://myaelmendez.github.io/estate.json"},
        {"what": "zacapa.ai: Nurturing Little Lives A.C., asociación civil de Zacapa, Guatemala, dedicada a la educación; inscripción al Diplomado en Transformación Digital, código de clase fpbc3kw",
         "credit": "zacapa.ai · LutheranInstitute/zacapa-ai", "license": "contenido CC BY 4.0", "url": "https://zacapa.ai/"},
        {"what": "dominios en pantalla (cli.llc, llm.store, privateclient.ai, wætz.com, æl.net, zacapa.ai): registro del portafolio de dominios de Yael",
         "credit": "Yael Méndez (portafolio)", "license": "dato del principal"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Sol (G-D-Em-C-G-D-C-D, 80 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "dibujo de línea, naranja dibujada, tipografía y animación (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_clillc.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 F2", "Asimov · tiny-voca-latam es-419 M2"],
                "ae_dude": "æ dude · Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: Cli🍊LLC, la one person company y su finca, solo con hechos de cli.llc y zacapa.ai", "💧 voz: tiny-voca-latam es-419 F2/M2, en CPU",
             "🦞 muda: 7 escenas de línea + æ dude (línea → neón), 30 fps, 1080×1920", "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS",
             "📟 recibo: este manifiesto"]})

# ---------- #ELENCO (es-419) · tools/film_elenco.py ----------
# Cast as of 2026-11-30 (Yael, matching cli.llc): wætz = M2 +2.0, Asimov = F2 −1.5. Shifts read as semitones (cli.llc does not state the unit).
_TVL_ES = {"model": "tiny-voca-latam (tiny-voca-es + LATAM pronunciation map)", "model_url": "https://github.com/LutheranInstitute/tiny-voca-latam",
           "model_license": "GPL-3.0-or-later (code/demo); underlying tiny-voca-es model Apache-2.0", "short": "tiny-voca-latam es-419",
           "short_license": "GPL-3.0 · modelo base Apache-2.0", "language": "es-419"}
for _k, _c, _v, _st, _code, _role, _hz in (("nous-es", "nous", "F2", 0.0, "F2", "ROOT VOICE", 2663), ("hermes-es", "hermes", "M2", 0.0, "M2", "BUILD VOICE", 2906),
                                         ("waetz-es", "waetz", "M2", 2.0, "M2 +2.0", "TEST PILOT", 3491), ("menlo-es", "menlo", "M2", -3.5, "M2 −3.5", "UPSTREAM", 2363),
                                         ("asimov-es", "asimov", "F2", -1.5, "F2 −1.5", "BODY", 1459)):
    VOICES[_k] = dict(_TVL_ES, character=_c, voice=_code, base_speaker=_v, pitch_shift_semitones=_st, cli_llc={"code": _code, "role": _role, "spectral_centroid_hz": _hz},
                      shift_method="ffmpeg rubberband pitch=2^(st/12), formant shifted" if _st else "none")
EL_DIR = WORK + "/film/elenco-es"
_EL = json.load(open(EL_DIR + "/script.json"))
_EL_C = json.load(open(EL_DIR + "/centroids.json"))
_EL_T = {"1": 0.6, "2": 6.809, "3": 13.571, "4": 20.739, "5": 30.242, "6": 37.12, "7": 43.724, "8": 49.984}   # = film_elenco.py timeline (VO start, s)
def _eldur(n):
    import wave, glob
    return round(max(wave.open(f).getnframes() / wave.open(f).getframerate() for f in glob.glob(f"{EL_DIR}/vo/{n:02d}-[!r]*.wav")), 2)
EL_SCRIPT = [{"n": l["n"], "start": _EL_T[str(l["n"])], "end": round(_EL_T[str(l["n"])] + _eldur(l["n"]), 2),
              "speaker": {"nous": "F2", "hermes": "M2", "menlo": "M2 −3.5", "waetz": "M2 +2.0", "asimov": "F2 −1.5", "duo": "M2 +2.0 + F2 −1.5"}[l["who"]],
              "character": l["who"], "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"],
              "measured_centroid_hz": {k.split("-")[1]: v["centroid_hz"] for k, v in _EL_C["per_line"].items() if v["line"] == l["n"]}} for l in _EL]
EL_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "#ELENCO · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_elenco.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute"}
FILMS.insert(0, {
    "slug": "elenco-es", "title": "#ELENCO", "title_alt": "Nuestro cast: cinco voces de dos hablantes ONNX locales, cada una presentándose con su propia voz",
    "language": "es-419", "src": EL_DIR + "/final.mp4", "created": "2026-11-30", "license": EL_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "nous", "credit": "nous girl (F2)", "voice": "nous-es"}, {"id": "hermes", "credit": "hermes-agent (M2)", "voice": "hermes-es"},
             {"id": "menlo", "credit": "menlo-research (M2 −3.5)", "voice": "menlo-es"}, {"id": "waetz", "credit": "wætz (M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "asimov-agent (F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "cinco voces: nous girl, hermes-agent, menlo-research, wætz y Asimov (wætz = M2 +2.0, Asimov = F2 −1.5)",
    "index_cast_note": "cinco voces · wætz M2 +2.0 · Asimov F2 −1.5",
    "voices": ["nous-es", "hermes-es", "menlo-es", "waetz-es", "asimov-es"], "script": EL_SCRIPT,
    "script_note": ("Cada voz se presenta con su propia voz: tiny-voca-latam es-419 F2/M2 a velocidad 1.15 en CPU (tools/render.mjs), y luego el desplazamiento de tono de cli.llc "
                    "(leído como semitonos; cli.llc no da la unidad) con ffmpeg rubberband. La línea 7 la dicen wætz y Asimov a la vez. "
                    "Las líneas en español son traducciones de Hark del inglés de cli.llc (en primera persona donde se presentan); «la autoridad final es humana» resume la línea de nous girl. "
                    "tts_input es lo que leyó el sintetizador (respellings como «nus gérl», «érmes éiyent», «uéts»); text.es es el subtítulo. La traducción EN es de Hark, pendiente de revisión de Yael. "
                    "No se agregan rasgos fuera de cli.llc."),
    "notes": {"centroids": {"cli_llc_hz": {"nous": 2663, "hermes": 2906, "waetz": 3491, "menlo": 2363, "asimov": 1459},
                            "measured_hz_mean": _EL_C["per_voice_mean_hz"], "method": _EL_C["method"],
                            "match": False,
                            "note": ("Los centroides medidos en estas líneas NO coinciden con los de cli.llc (método y textos de cli.llc desconocidos). "
                                     "En pantalla se muestran ambos valores: «cli.llc» y «medido aquí».")},
              "cast_change": "Desde esta película: wætz = M2 +2.0 (test pilot), Asimov = F2 −1.5 (body), como en cli.llc (Yael, 2026-11-30). Las películas anteriores a clillc-es usaron el elenco inverso.",
              "menlo": "menlo-research se refiere a Menlo Research real (upstream del CAD Asimov-1). Se usa solo la redacción de cli.llc; no implica aval de Menlo Research.",
              "pitch_unit": "cli.llc escribe +2.0 / −3.5 / −1.5 sin unidad; aquí se aplicaron como semitonos."},
    "sources": [
        {"what": "cli.llc (301 → myaelmendez.github.io), sección «five voices · derived from two local ONNX speakers, each proven distinct by measured spectral centroid»: nombres, códigos, roles, Hz y descripciones de nous girl, hermes-agent, wætz, menlo-research y asimov-agent",
         "credit": "Yæl Méndez · MYaelMendez/MYaelMendez.github.io", "license": "cita (leído 2026-11-30)", "url": "https://cli.llc"},
        {"what": "Menlo Research, upstream del CAD Asimov-1 (mencionado como en cli.llc; sin aval)", "credit": "Menlo Research", "license": "CERN-OHL-S-2.0 (CAD)", "url": "https://github.com/menloresearch/asimov-1"},
        {"what": "centroides espectrales medidos de cada línea (librosa), centroids.json en el taller", "credit": "Hark · tools/film_elenco.py", "license": "dato medido"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Fa (F-C-Dm-Bb-F-C-Bb-C, 76 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "glifos de una sola línea por voz (raíz, arnés, fuente→CAD, pregunta→alto→regla, cuerpo→firma), tipografía y animación (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_elenco.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; corte sin aprobar)",
                "voices": ["nous girl · tiny-voca-latam es-419 F2", "hermes-agent · M2", "menlo-research · M2 −3.5", "wætz · M2 +2.0", "asimov-agent · F2 −1.5"],
                "ae_dude": "æ dude · Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: presentar el elenco de cli.llc, cada voz con su propia voz, sin rasgos inventados", "💧 voz: tiny-voca-latam es-419 F2/M2 + desplazamientos de cli.llc, en CPU",
             "🦞 muda: 4 escenas de línea (un glifo por voz) + æ dude (línea → neón), 30 fps, 1080×1920", "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS",
             "📟 recibo: este manifiesto, con los Hz de cli.llc y los medidos"]})

# ---------- Opensourceware since 1517 (es-419) · tools/film_oswware.py ----------
OW_DIR = WORK + "/film/osw-since-1517-es"
_OW = json.load(open(OW_DIR + "/script.json"))
_OW_T = {"1": 1.3, "2": 6.249, "3": 11.343, "4": 14.209, "5": 16.771, "6": 22.943, "7": 26.884, "8": 32.069, "9": 34.701,
         "10": 42.502, "11": 44.7, "12": 46.516, "13": 53.845}   # = film_oswware.py timeline (VO start, s)
def _owdur(n, who):
    import wave
    w = wave.open(f"{OW_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
OW_SCRIPT = [{"n": l["n"], "start": _OW_T[str(l["n"])], "end": round(_OW_T[str(l["n"])] + _owdur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _OW]
OW_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "Opensourceware since 1517 · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_oswware.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute",
          "cad": "FreeCAD 1.0 (LGPL-2.1-or-later) · Agentic-CAD = fork público de FreeCAD de Yael (LGPL-2.1-or-later); el modelo 3D es un prototipo no publicado en el fork"}
FILMS.insert(0, {
    "slug": "opensourceware-since-1517-es", "title": "Opensourceware since 1517",
    "title_alt": "Open source no es solo código: es ware, cosas que cualquiera puede hacer. De 1517 a la línea que se vuelve objeto",
    "language": "es-419", "src": OW_DIR + "/final.mp4", "created": "2026-12-01", "license": OW_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": OW_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «óupen sórs», «óupen sórs wer», «Eyéntic CAD», «Fri CAD», «fórk»); text.es es el subtítulo. "
                    "Título en pantalla tal como lo escribió Yael. Guion de Hark sobre la idea de Yael; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Distinta de #opensourcesince1517: reutiliza sus hechos y fuentes, no su guion."),
    "notes": {"door": "Las 95 tesis (31 oct 1517) son un hecho; clavarlas en la puerta se marca «Según la tradición».",
              "fork": ("«Un fork, antes de la palabra» es metáfora. El Septembertestament (1522) no fue la primera Biblia en alemán: hubo 18 Biblias impresas en alemán desde 1466 (Mentelin). "
                       "El brief decía «el primer fork»; se suavizó a «un fork»."),
              "open_source_date": "OSI fecha la sesión en Palo Alto el 3 feb 1998; el relato de Christine Peterson (2018) ubica la reunión clave el 5 feb 1998. En pantalla se muestran ambas.",
              "opensourceware_word": ("La palabra «opensourceware» ya circulaba: el dominio opensourceware.net fue capturado por la Wayback Machine el 23 may 2002. "
                                      "No se afirma que Yael la haya acuñado; la película dice que Yael la vive."),
              "agentic_cad": ("Las imágenes 1D→2D→3D son del prototipo æ dude · Agentic-CAD (30 nov 2026): generado con FreeCAD 1.0 sin cabeza (binarios de Debian), "
                              "no con una compilación del fork MYaelMendez/Agentic-CAD; el modelo aún no está en el fork. En pantalla: «prototipo Agentic-CAD … motor: FreeCAD 1.0». "
                              "«Listo para imprimir» = STL estanco de 127 mm de alto; no se ha impreso."),
              "signature": "El recuadro «FIRMA DEL PRINCIPAL» queda vacío a propósito: approved_by_principal: false."},
    "sources": [
        {"what": "1517: 95 tesis de Lutero, Wittenberg, 31 oct 1517, para un debate académico; la clavada en la puerta es tradición; la imprenta las difundió en pocas semanas",
         "credit": "Encyclopaedia Britannica, «Ninety-five Theses»", "license": "cita factual", "url": "https://www.britannica.com/event/Ninety-five-Theses"},
        {"what": "1522: Septembertestament, traducción de Lutero del Nuevo Testamento al alemán (apoyada en el griego de Erasmo, 1519); 18 Biblias impresas en alemán entre 1466 y 1522",
         "credit": "Stiftung Luthergedenkstätten, «Luthers Septembertestament» (2022)", "license": "cita factual", "url": "https://www.luthermuseen.de/news/luthers-septembertestament-0"},
        {"what": "Mentelin-Bibel (1466), primera Biblia impresa en alemán", "credit": "Library of Congress, «The Mentelin Bible»", "license": "cita factual", "url": "https://www.loc.gov/item/2021667069"},
        {"what": "1998: la etiqueta «open source» nace en una sesión de estrategia el 3 feb 1998 en Palo Alto; la propuso Christine Peterson",
         "credit": "Open Source Initiative, «History of the OSI»", "license": "CC BY 4.0", "url": "https://opensource.org/history"},
        {"what": "relato de primera mano de Christine Peterson (ubica la reunión clave el 5 feb 1998)",
         "credit": "Christine Peterson, «How I coined the term 'open source'», opensource.com, 2018", "license": "CC BY-SA 4.0", "url": "https://opensource.com/article/18/2/coining-term-open-source-software"},
        {"what": "uso previo de «opensourceware»: opensourceware.net capturado el 23 may 2002",
         "credit": "Internet Archive, Wayback Machine (CDX)", "license": "cita factual", "url": "https://web.archive.org/web/20020523075243/http://www.opensourceware.net/"},
        {"what": "Agentic-CAD: fork público de FreeCAD de Yael (MYaelMendez/Agentic-CAD), LGPL-2.1-or-later",
         "credit": "Yael Méndez · FreeCAD project", "license": "LGPL-2.1-or-later", "url": "https://github.com/MYaelMendez/Agentic-CAD"},
        {"what": "imágenes 1D línea → 2D boceto → 3D sólido (ae-dude-agentic-cad-preview.mp4) y hoja TechDraw (ae-dude-drawing-sheet.png) del prototipo æ dude · Agentic-CAD, generados con FreeCAD 1.0 sin cabeza en CPU",
         "credit": "Hark para Yael Méndez · æ dude © Yael Méndez · Lutheran Institute · motor FreeCAD 1.0", "license": "CC BY 4.0 (imágenes) · FreeCAD LGPL-2.1-or-later", "url": "https://www.freecad.org"},
        {"what": "principio «Evidence ≠ Authority: supervision informs, the human decides»", "credit": "Yael Méndez", "license": "CC BY 4.0 (con la película)"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Mi (E-B-C#m-A-E-B-A-B, 74 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "dibujo de línea (código→libro→taza, puerta, prensa, fork, terminal, navegador, firma), tipografía y animación (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_oswware.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; idea y título; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "cad": ["FreeCAD 1.0 · LGPL-2.1-or-later (motor del prototipo)", "Agentic-CAD · fork público de FreeCAD de Yael Méndez, LGPL-2.1-or-later · prototipo æ dude (no publicado en el fork)"],
                "ae_dude": "æ dude · Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: open source no es solo código, es ware; de 1517 a la línea que se vuelve objeto", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 5 escenas de línea + metraje del prototipo Agentic-CAD (1D→2D→3D) + æ dude (línea → neón), 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto; la firma del principal queda pendiente"]})

# ---------- ¿Aguanta æ dude? (es-419) · tools/film_aguanta.py · sequel to Opensourceware since 1517 ----------
AG_DIR = WORK + "/film/aguanta-ae-dude-es"
_AG = json.load(open(AG_DIR + "/script.json"))
_AG_T = {"1": 1.1, "2": 4.537, "3": 12.069, "4": 15.673, "5": 19.513, "6": 24.154, "7": 27.302, "8": 31.0, "9": 34.94,
         "10": 39.022, "11": 44.798, "12": 48.499, "13": 55.674}   # = film_aguanta.py timeline (VO start, s)
def _agdur(n, who):
    import wave
    w = wave.open(f"{AG_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
AG_SCRIPT = [{"n": l["n"], "start": _AG_T[str(l["n"])], "end": round(_AG_T[str(l["n"])] + _agdur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _AG]
AG_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "¿Aguanta æ dude? · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_aguanta.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute",
          "cad_fem": "FreeCAD 1.0 (LGPL-2.1-or-later) · CalculiX ccx 2.23 (GPL-2.0-or-later) · Gmsh (GPL-2.0-or-later)"}
FILMS.insert(0, {
    "slug": "aguanta-ae-dude-es", "title": "¿Aguanta æ dude?",
    "title_alt": "Secuela de Opensourceware since 1517: requisitos en Excel y XML → FreeCAD → CalculiX → de vuelta al Excel. Todo Opensourceware, $0, en CPU",
    "language": "es-419", "src": AG_DIR + "/final.mp4", "created": "2026-12-01", "license": AG_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": AG_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «a e dud», «éksel», «ex-em-ele», «Fri, cad», «Cálculix», «niútons», «pe, ele, a», «Ráino», «sap dos mil», «ce pe u», «óupen sórs wer»); text.es es el subtítulo. "
                    "Título de trabajo de Yael. Guion de Hark sobre el brief de Yael; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Cada número sale de la tubería de ingeniería abierta (requirements.xlsx/.xml, results.xml, fem/result_*.json)."),
    "notes": {"simulation": ("Todo es simulación (FEM lineal estático, CalculiX). La pieza no se ha impreso ni probado físicamente; "
                             "en pantalla: «SIMULACIÓN · NO IMPRESA · NO PROBADA»."),
              "load_case": ("El empuje de 2 N se aplica fuera del plano (−Y, eje débil) sobre la franja superior de 2 mm de la silueta, "
                            "que es lo más alto de la æ (encima de la cabeza), no la cabeza en sí; más gravedad; base del soporte fija. "
                            "La nota de R-LOAD-02 en requirements.xml dice «top of head»; la película sigue la carga realmente aplicada."),
              "numbers": ("Rev A, 4.0 mm: desplazamiento máx. 1.243 mm (> 1 mm) → FALLA; von Mises 4.66 MPa. "
                          "Rev B, 4.5 mm: 0.899 mm → PASA; von Mises 3.87 MPa (límite 26.25 MPa = fluencia 52.5 / FS 2). "
                          "Masa PLA 56.11 → 60.70 g (+4.59 g, dicho «4.6 g»). La voz dice «1.24» para 1.243."),
              "margin": "Margen ≈ 10 %: (1 − 0.899) / 1 = 10.1 % sobre el límite de desplazamiento; el de esfuerzo es mucho mayor.",
              "deformation": "Las formas deformadas están exageradas (×8 / ×11) para que se vean; los valores no.",
              "model_image": ("La imagen del modelo en la escena 2 es un render (matplotlib, CPU) del STL que exportó FreeCAD 1.0 "
                              "(out/ae-dude-osw.stl, rev A), no una captura de la interfaz de FreeCAD."),
              "alternatives": ("Rhino y SAP2000 se mencionan solo como las herramientas comerciales que muchos usan; "
                               "aquí se probaron alternativas abiertas (FreeCAD; CalculiX + Gmsh). No se comparan ni se descalifican."),
              "svg": ("El paso imagen→SVG con Unlimited-SVG no se completó (no cupo en la RAM del entorno); la película no lo menciona "
                      "y no afirma que se haya usado. La línea æ dude viene de LutheranInstitute/ae-dude."),
              "pipeline": "Tubería prototipo (no publicada): /workspace/work/osw-pipeline (2 núcleos arm64, sin GPU, $0).",
              "signature": "El recuadro «FIRMA DEL PRINCIPAL» queda vacío a propósito: approved_by_principal: false."},
    "sources": [
        {"what": "requisitos (R-GEO-01 127 mm, R-GEO-02 4.0 → 4.5 mm, R-MAT-01 PLA, R-LOAD-02 2 N, R-ACC-02 < 1 mm, R-ACC-01 < 26.25 MPa) en requirements.xlsx y requirements.xml (+ XSD)",
         "credit": "Yael Méndez (brief) · tubería #OSW de Hark", "license": "dato del proyecto (prototipo no publicado)"},
        {"what": "resultados por revisión: hoja «Results» de requirements.xlsx y results.xml (rev A FAIL, rev B PASS); fem/result_relief.json y fem/result_relief-4p5.json",
         "credit": "write_results.py · CalculiX", "license": "dato medido (simulación)"},
        {"what": "PLA: módulo 3250 MPa, fluencia 52.5 MPa (XY), gravedad específica 1.24",
         "credit": "Ultimaker PLA Technical data sheet", "license": "cita factual", "url": "https://um-support-files.ultimaker.com/materials/2.85mm/tds/PLA/Ultimaker-PLA-TDS-v5.00.pdf"},
        {"what": "PLA: coeficiente de Poisson 0.36 (no está en la hoja de Ultimaker)",
         "credit": "FreeCAD 1.0, tarjeta PLA-Generic (Uwe Stöhr)", "license": "CC-BY-3.0", "url": "https://raw.githubusercontent.com/FreeCAD/FreeCAD/1.0.0/src/Mod/Material/Resources/Materials/Standard/Thermoplast/PLA-Generic.FCMat"},
        {"what": "FreeCAD 1.0 sin cabeza (Spreadsheet, PartDesign, FEM): modelo paramétrico y preparación del análisis", "credit": "FreeCAD project", "license": "LGPL-2.1-or-later", "url": "https://www.freecad.org"},
        {"what": "CalculiX ccx 2.23: solución FEM (Tet10, 176 354 y 185 449 nodos)", "credit": "Guido Dhondt · CalculiX", "license": "GPL-2.0-or-later", "url": "http://www.calculix.de/"},
        {"what": "Gmsh: malla tetraédrica (llamado por FreeCAD FEM)", "credit": "C. Geuzaine, J.-F. Remacle · Gmsh", "license": "GPL-2.0-or-later", "url": "https://gmsh.info/"},
        {"what": "imágenes FEM: out/ae-dude-fem-relief-9x16.mp4 (rev A, deformada exagerada), out/ae-dude-fem-relief-4p5.png (rev B, deformada ×11); render del STL out/ae-dude-osw.stl",
         "credit": "Hark para Yael Méndez · render_fem.py / model_render.py (matplotlib, CPU) · æ dude © Yael Méndez · Lutheran Institute", "license": "CC BY 4.0 (imágenes)"},
        {"what": "principio «Evidence ≠ Authority: supervision informs, the human decides»", "credit": "Yael Méndez", "license": "CC BY 4.0 (con la película)"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en La (A-E-F#m-D-A-E-D-E, 78 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "tablas, vista lateral de la carga, medidores, sellos y firma (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_aguanta.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; idea, título y brief; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "cad_fem": ["FreeCAD 1.0 · LGPL-2.1-or-later", "CalculiX ccx 2.23 · GPL-2.0-or-later", "Gmsh · GPL-2.0-or-later"],
                "material": "PLA: Ultimaker PLA TDS (E, fluencia, densidad) · Poisson: tarjeta PLA-Generic de FreeCAD (CC-BY-3.0)",
                "ae_dude": "æ dude © Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: ¿aguanta æ dude? La tubería abierta de ingeniería, con números reales", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 6 escenas (Excel/XML → FreeCAD → CalculiX rev A → rev B → Results → firma) + æ dude (línea → neón), 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto; la firma del principal queda pendiente"]})

# ---------- ORIGIN · æ://🛩️ (es-419) · tools/film_origin.py · real footage of myaelmendez.github.io/origin/flight ----------
OR_DIR = WORK + "/film/origin-flight-es"
_OR = json.load(open(OR_DIR + "/script.json"))
_OR_T = {"1": 0.9, "2": 5.814, "3": 11.009, "4": 15.398, "5": 18.329, "6": 23.963, "7": 28.462, "8": 33.451, "9": 36.38,
         "10": 39.875, "11": 43.554, "12": 48.906, "13": 56.683}   # = film_origin.py timeline (VO start, s)
def _ordur(n, who):
    import wave
    w = wave.open(f"{OR_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
OR_SCRIPT = [{"n": l["n"], "start": _OR_T[str(l["n"])], "end": round(_OR_T[str(l["n"])] + _ordur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _OR]
OR_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "ORIGIN · æ://🛩️ · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_origin.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute",
          "game": "ORIGIN (myaelmendez.github.io/origin/flight) · MIT, según su código fuente · inspirado en LOWLIGHT © 2026 Kevin Ngo, MIT (github.com/kevintngo/lowlight)",
          "footage_note": "El metraje muestra la página ORIGIN (MIT); se incluye en esta película con atribución. La película no relicencia el juego."}
FILMS.insert(0, {
    "slug": "origin-flight-es", "title": "ORIGIN · æ://🛩️",
    "title_alt": "Cada fork reclama su propio origen x0:y0:z0:æ0: despegas desde el tuyo y enciendes la red æ, nodo a nodo. Metraje real del juego en el navegador",
    "language": "es-419", "src": OR_DIR + "/final.mp4", "created": "2026-12-01", "license": OR_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i> · juego ORIGIN y LOWLIGHT: MIT", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": OR_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «fórk», «Órigin», «Práivet Cláient», «a e ele punto net», «Méni éiyents. Uán prínsipal», «Lóu láit», «óupen sórs wer», «estárt a bísnes»); text.es es el subtítulo. "
                    "Guion de Hark sobre el brief de Yael; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Las líneas 7 y 8 (el humano vuela; los agentes son los nodos; Many agents. One principal.) son una lectura, no una función del juego."),
    "notes": {"footage": ("Metraje real: la página en vivo https://myaelmendez.github.io/origin/flight/ (HTTP 200) abierta en Chromium sin cabeza (Playwright) "
                          "a 540×960 CSS px con device scale 2 (1080×1920). El código de la página dibuja cada cuadro; un reloj virtual "
                          "(performance.now + requestAnimationFrame) la avanza a 30 fps exactos y Math.random tiene semilla, así que la captura es reproducible. "
                          "Se usaron los controles de la propia página: clic en «Despegar» (#bPlay) y movimientos reales del puntero (pointermove) apuntando al próximo portal "
                          "(piloto con script, no un humano). Al final el piloto se aleja de los portales a propósito para mostrar «CAE LA NOCHE». "
                          "Resultado de esa partida: 34 nodos, mejor racha ×34. El juego es canvas 2D (no usa WebGL). "
                          "Se instaló Noto Color Emoji en el navegador para que el 🛩️ del título se viera. Herramienta: tools/film_origin.py + capture.py (workdir)."),
              "nightfall": ("En español la pantalla final dice «CAE LA NOCHE» (en inglés «NIGHTFALL»): la luz se gasta con el tiempo, cada portal acertado la recarga "
                            "y cada portal fallado la baja y corta la racha."),
              "nodes": "Ocho nodos, en el orden de la lista NODES de la página: x0:y0:z0:æ0, æææ.com, PrivateClient.ai, æl.net, L:// Institute, cli.llc, Teología LATAM, #OSW.",
              "interpretation": ("«El humano vuela; los agentes son los nodos» es una lectura de Hark marcada en pantalla como «UNA LECTURA · INTERPRETACIÓN»; "
                                 "el juego no lo afirma. «Many agents. One principal.» es una invariante de æ de Yael Méndez, no un texto del juego. "
                                 "«Cada fork reclama su propio origen» sigue el modelo fork de æ; el juego solo muestra x0:y0:z0:æ0 como origen y primer nodo."),
              "lowlight": ("LOWLIGHT es de Kevin Ngo (© 2026, MIT); su repositorio tiene un solo index.html (~11 KB) y la licencia, sin README. "
                           "La página ORIGIN dice «Inspired by LOWLIGHT» y que su propio código es «a fresh, readable rewrite (canvas 2D, no WebGL needed), released under MIT as well». "
                           "La película no afirma que Yael haya escrito LOWLIGHT ni que ORIGIN sea una copia de LOWLIGHT."),
              "startabusiness": "«#opensourceware → #startabusiness» es el arco de la marca de Yael (cli.llc); ORIGIN no vende ni constituye nada.",
              "music": "La música de la película es la partitura procedural de la sala; los tonos del juego (♪) no se grabaron."},
    "sources": [
        {"what": "ORIGIN · æ://🛩️ PRIVATE CLIENT · x0:y0:z0:æ0: código fuente y comportamiento (HUD nodos/racha, botones Despegar / Volar otra vez / Compartir, EN, ♪, CAE LA NOCHE / NIGHTFALL, lista NODES, nota de licencia MIT)",
         "credit": "Yæl Méndez · MYaelMendez/MYaelMendez.github.io", "license": "MIT (según el código fuente)", "url": "https://myaelmendez.github.io/origin/flight/"},
        {"what": "LOWLIGHT (index.html + LICENSE), en el que se inspira ORIGIN", "credit": "Kevin Ngo", "license": "MIT · Copyright (c) 2026 Kevin Ngo", "url": "https://github.com/kevintngo/lowlight"},
        {"what": "metraje: captura cuadro a cuadro de la página en vivo (Chromium sin cabeza vía Playwright, reloj virtual 30 fps, piloto con script)", "credit": "Hark para Yael Méndez · capture.py", "license": "juego MIT · captura CC BY 4.0 con la película"},
        {"what": "modelo fork de æ: «Every fork claims its own x0:y0:z0:æ0»; invariante «Many agents. One principal.»", "credit": "Yael Méndez", "license": "CC BY 4.0 (con la película)"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Re (D-A-Bm-G-D-A-G-A, 84 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "forks y orígenes, ruta de vuelo, jet de línea, diagrama humano/nodos, tarjetas de crédito y «Vuela tú» (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_origin.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold; emoji 🛩️: Noto Color Emoji", "credit": "URW++ / JetBrains / DejaVu / Google", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu / OFL-1.1"}],
    "credits": {"direction": "Yael Méndez (principal; brief; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "game": "ORIGIN · æ://🛩️ · Yæl Méndez (MIT)", "inspiration": "LOWLIGHT · Kevin Ngo (MIT) · github.com/kevintngo/lowlight",
                "ae_dude": "æ dude © Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: ORIGIN, despegar desde tu propio x0:y0:z0:æ0 y encender la red æ", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 3 tarjetas de línea + 3 tomas reales del juego (despegue, racha, cae la noche) + æ dude (línea → neón), 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto; la firma del principal queda pendiente"]})

# ---------- Ola abierta: emprende (es-419) · tools/film_ola.py · #elearnlatam → #emprendelatam ----------
OL_DIR = WORK + "/film/ola-abierta-emprende-es"
_OL = json.load(open(OL_DIR + "/script.json"))
_OL_T = {"1": 1.0, "2": 4.116, "3": 6.699, "4": 10.787, "5": 13.741, "6": 21.219, "7": 25.26, "8": 28.524, "9": 32.501,
         "10": 39.103, "11": 43.619, "12": 48.859, "13": 56.706}   # = film_ola.py timeline (VO start, s)
def _oldur(n, who):
    import wave
    w = wave.open(f"{OL_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
OL_SCRIPT = [{"n": l["n"], "start": _OL_T[str(l["n"])], "end": round(_OL_T[str(l["n"])] + _oldur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _OL]
HF_URL = "https://huggingface.co/blog/huggingface/state-of-os-hf-fall-2026"
HF_CREDIT = "Ian Reynolds, Avijit Ghosh, Brigitte Tousignant, Adina Yakefu, Irene Solaiman · Hugging Face Blog, «State of Open Source on Hugging Face: Fall 2026», 30 nov 2026"
OL_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "Ola abierta: emprende · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_ola.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute",
          "facts": "Cifras citadas (hechos) del informe de Hugging Face, con atribución; la película no reproduce sus gráficas."}
FILMS.insert(0, {
    "slug": "ola-abierta-emprende-es", "title": "Ola abierta: emprende",
    "title_alt": "#elearnlatam → #emprendelatam: la ola abierta en números, según Hugging Face (otoño 2026), y lo que una persona puede construir con ella",
    "language": "es-419", "src": OL_DIR + "/final.mp4", "created": "2026-12-01", "license": OL_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": OL_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «Jáguin Feis», «ge ele eme», «el Jab», «déita sets», «eme, ce, pe», «espéis», «Jérmes», «Ínkling», «I lérn látam»); text.es es el subtítulo. "
                    "Brief de Yael: que motive a usar #opensourceware (#elearnlatam) para #startabusiness (#emprendelatam). Guion de Hark; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Cada cifra es una afirmación de los autores del informe de Hugging Face (dicho «según Hugging Face»)."),
    "notes": {"facts_used": ("Seis cifras del informe: (1) los modelos abiertos van ~2 a 5 meses detrás de los propietarios con puntajes comparables (AI World Composite Leaderboard, según el benchmark) "
                             "a ~una décima parte del costo (precios por token); (2) DeepSWE (sept. 2026): GLM-5.3 $3.99 por tarea vs $13.41 de un modelo cerrado líder, ~70 % menos, 69 % vs 70 % de tareas resueltas; "
                             "(3) el Hub: más de 3 millones de modelos públicos, 1 millón de datasets, 1.5 millones de Spaces; (4) 81 % de los datasets los suben usuarios individuales (19 % organizaciones); "
                             "(5) agentes, herramientas e infraestructura MCP: ~20 % de los Spaces nuevos clasificables en ene–sep 2026, frente a 3 % en 2024; (6) ~44 % de los Spaces muestran modelos de menos de mil millones de parámetros."),
              "closed_model": "El modelo propietario de DeepSWE no se nombra en la película («un modelo cerrado líder»); el informe lo nombra.",
              "tenth": "«Una décima parte del costo» es la frase del informe («roughly a tenth of the cost»), basada en precios por token; no es una promesa de costo para un negocio.",
              "seventy": "$3.99 vs $13.41 = 70.2 % menos; el informe dice «roughly 70% less». La voz dice «setenta por ciento menos»; la pantalla «≈ −70 %».",
              "lab": ("Escena 6 («nuestro agente»): Hermes = fork LutheranInstitute/hermes-agent (bucle) y Asimov = cuerpo vía LutheranInstitute/asimov-walker existen; "
                      "Inkling-2-Mini como cerebro local es una propuesta, aún no integrada: en pantalla «EN CAMINO». "
                      "El informe menciona Hermes entre los arneses abiertos con más estrellas en GitHub e Inkling-2-Mini (Thinking Machines) como el debut occidental más rápido del Hub; no menciona al Instituto."),
              "startabusiness": ("«Una persona puede» es el llamado de la película, no una cifra del informe. La película no promete ingresos ni costo cero para un negocio; "
                                 "solo cita el costo de los modelos según Hugging Face. Sin productos pagos, enlaces de afiliado ni ventas."),
              "hashtags": "#elearnlatam y #emprendelatam son las versiones en español de #opensourceware y #startabusiness (brief de Yael)."},
    "sources": [
        {"what": "todas las cifras de la película (ver notes.facts_used)", "credit": HF_CREDIT, "license": "cita factual con atribución", "url": HF_URL},
        {"what": "Hermes: fork LutheranInstitute/hermes-agent (de NousResearch/hermes-agent) y puente asimov-walker", "credit": "Nous Research · Lutheran Institute", "license": "licencias de cada repositorio (ver upstream)", "url": "https://github.com/LutheranInstitute/hermes-agent"},
        {"what": "Asimov (cuerpo; nombre del personaje Asimov)", "credit": "Asimov 1 © Menlo Research", "license": "CERN-OHL-S-2.0", "url": "https://github.com/menloresearch/asimov-1"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Sol (G-D-Em-C-G-D-C-D, 80 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "etiqueta de precio, línea de tiempo, barras, cuadrícula de 100 puntos, chip < 1B, nodos del agente y ola (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_ola.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; brief; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "facts": "Fuente: Hugging Face, State of Open Source, otoño 2026 (" + HF_CREDIT + ")",
                "ae_dude": "æ dude © Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: que motive a usar #opensourceware (#elearnlatam) para #startabusiness (#emprendelatam)", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 7 escenas de línea (¿cuánto cuesta? → brecha y costo → DeepSWE → el Hub → agentes y modelos pequeños → nuestro agente → aprende/emprende abierto) + æ dude (línea → neón), 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto; la firma del principal queda pendiente"]})

# ---------- No empieces de cero: tu propia sala (es-419) · tools/film_sala.py · tutorial sequel to «Ola abierta: emprende» ----------
TS_DIR = WORK + "/film/tu-sala-es"
_TS = json.load(open(TS_DIR + "/script.json"))
_TS_T = {"1": 0.8, "2": 2.142, "3": 5.331, "4": 9.661, "5": 14.186, "6": 18.322, "7": 23.652, "8": 28.488, "9": 33.263,
         "10": 37.451, "11": 43.501, "12": 50.133, "13": 56.984}   # = film_sala.py timeline (VO start, s)
def _tsdur(n, who):
    import wave
    w = wave.open(f"{TS_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
TS_SCRIPT = [{"n": l["n"], "start": _TS_T[str(l["n"])], "end": round(_TS_T[str(l["n"])] + _tsdur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _TS]
TS_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "No empieces de cero: tu propia sala · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_sala.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute"}
FILMS.insert(0, {
    "slug": "tu-sala-es", "title": "No empieces de cero: tu propia sala",
    "title_alt": "Tutorial, secuela de «Ola abierta: emprende»: haz fork de esta sala (molt-photos), publícala con GitHub Pages, ponle tu marca y sube tus propias películas. Gratis, con crédito",
    "language": "es-419", "src": TS_DIR + "/final.mp4", "created": "2026-12-01", "license": TS_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i>", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": TS_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «Guít jab», «mólt fóutos», «fórk», «sétings», «péiyes», «méin», «punto ai óu», «ese doble ve», «bild punto pai», «a e dud», «I lérn látam»); text.es es el subtítulo. "
                    "Brief de Yael: enseñar a usar æ://motion_pictures para hacer películas con su propia marca, sin empezar de cero. Guion de Hark; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Cada paso se comprobó contra el repositorio tal como está el 2026-12-01; la interfaz de GitHub está dibujada en línea (no son capturas), con las palabras que GitHub muestra en inglés."),
    "notes": {"steps_verified": ("Pasos que funcionan con los archivos tal como están (2026-12-01): "
                                 "(1) Fork de LutheranInstitute/molt-photos (repositorio público; no está marcado como plantilla, así que no hay «Use this template»); "
                                 "(2) en el fork, Settings → Pages → Build and deployment → Source «Deploy from a branch», Branch «main» y «/ (root)», Save; la sala queda en https://<usuario>.github.io/molt-photos/ "
                                 "(todas las rutas son relativas y hay .nojekyll: se probó servida bajo otra ruta, /mi-sala/, sin ningún 404); "
                                 "(3) marca, a mano en GitHub («Edit this file» → «Commit changes»): assets/icon.svg, colores en assets/sala.css (:root --paper --y --b --g), textos de index.html, anfitriones assets/waetz.webp y assets/asimov.webp, más README.md, motion_pictures.json y cast/*.json; "
                                 "(4) película: carpeta films/<slug>/ con video.mp4, poster.jpg, captions.es.vtt, captions.en.vtt, manifest.json (ae.motion_picture/0.1) e index.html, copiando una carpeta existente como molde («Add file» → «Upload files»); "
                                 "(5) agregarla a motion_pictures.json (films[]) y a la cartelera de index.html, y cambiar const V = 'molt-…' en sw.js (y quitar de SHELL lo que se borre, o el service worker no se instala)."),
              "gaps": ("Lo que un estudiante NO puede hacer solo con el repo: "
                       "(a) tools/build.py no es portátil: lee guiones y videos de rutas /workspace/work/… del taller del Instituto al importarse; en un fork falla con FileNotFoundError (probado). Por eso la película dice «por ahora, edita a mano». "
                       "(b) El video no se hace en el repo: tools/film_*.py son ejemplos (GPL) que dependen de rutas, voces (tiny-voca-latam) y recursos (ae-dude) fuera del repo. "
                       "(c) La marca está repartida en varios archivos; no hay un archivo único de configuración de marca. "
                       "(d) El final æ dude y los anfitriones wætz/Asimov son del Instituto (wætz: derechos pendientes de Yael; Asimov 1 © Menlo Research): hay que reemplazarlos. "
                       "No se cambió la estructura del repo; un archivo de marca o un build.py portátil quedan como propuesta para Yael."),
              "licenses": ("Si se reutiliza algo de la sala: las 7 películas recientes son CC BY 4.0 (crédito); las 3 primeras (waetz-asimov-01-es/en, laboratorio-de-voz-es) son CC BY-SA 4.0 (crédito + misma licencia); "
                           "el código (index.html, assets/*.js|css, sw.js, tools/) es GPL-3.0-or-later: un fork mantiene LICENSE. Las películas propias del estudiante llevan la licencia que el estudiante elija."),
              "pages": "GitHub Pages es gratis para repositorios públicos; la primera publicación tarda unos minutos. Si se renombra el fork, cambia el final de la URL.",
              "voices": "La película no remite a ningún servicio pago. El laboratorio de voz abierto (https://lutheraninstitute.github.io/tiny-voca-latam/, HTTP 200 el 2026-12-01) existe, pero la película no lo menciona.",
              "signature": "approved_by_principal: false hasta que Yael apruebe el corte."},
    "sources": [
        {"what": "repositorio LutheranInstitute/molt-photos (árbol, README, tools/build.py, tools/sw.template.js, sw.js, motion_pictures.json, assets/, LICENSE, LICENSE-FILMS.txt), leído el 2026-12-01; is_template: false, licencia GPL-3.0",
         "credit": "Lutheran Institute · Yael Méndez", "license": "GPL-3.0-or-later (código) · películas según su manifiesto", "url": "https://github.com/LutheranInstitute/molt-photos"},
        {"what": "sala publicada (GitHub Pages)", "credit": "Lutheran Institute", "license": "ver arriba", "url": "https://lutheraninstitute.github.io/molt-photos/"},
        {"what": "GitHub Pages: publicar desde una rama (Settings → Pages → Build and deployment → Deploy from a branch)", "credit": "GitHub Docs, «Configuring a publishing source for your GitHub Pages site»", "license": "cita factual", "url": "https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "música: progresión procedural original en Sol (G-D-Em-C-G-D-C-D, 80 bpm), sintetizada en Python (la de «Ola abierta: emprende»)", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "ventanas de GitHub dibujadas en línea, árbol de archivos, casillas de marca, tabla de licencias (Picasso line intelligence), PIL + ffmpeg en CPU", "credit": "Hark para Yael Méndez · tools/film_sala.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold", "credit": "URW++ / JetBrains / DejaVu", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu"}],
    "credits": {"direction": "Yael Méndez (principal; brief; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "ae_dude": "æ dude © Yael Méndez · Lutheran Institute (CC BY 4.0)", "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: no empieces de cero; usa æ://motion_pictures para hacer películas con tu propia marca", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 7 escenas de línea (no empieces de cero → Fork → Pages → tu marca → tu película → la verdad → tu firma) + æ dude (línea → neón), 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto, con los pasos comprobados y los huecos; la firma del principal queda pendiente"]})

# ---------- Luxar Lab · æ-space (es-419) · tools/film_luxar.py + tools/capture_luxar.py · real footage of luxar-lab/index.html ----------
LX_DIR = WORK + "/film/luxar-ae-space-es"
_LX = json.load(open(LX_DIR + "/script.json"))
_LX_T = {"1": 1.0, "2": 3.669, "3": 8.68, "4": 13.211, "5": 18.215, "6": 21.406, "7": 26.202, "8": 28.884, "9": 35.483,
         "10": 42.395, "11": 45.028, "12": 52.619}   # = film_luxar.py timeline (VO start, s)
def _lxdur(n, who):
    import wave
    w = wave.open(f"{LX_DIR}/vo/{n:02d}-{who}.wav"); return round(w.getnframes() / w.getframerate(), 2)
LX_SCRIPT = [{"n": l["n"], "start": _LX_T[str(l["n"])], "end": round(_LX_T[str(l["n"])] + _lxdur(l["n"], l["who"]), 2),
              "speaker": {"waetz": "M2 +2.0", "asimov": "F2 −1.5"}[l["who"]], "character": l["who"],
              "text": {"es": l["es"], "en": l["en"]}, "tts_input": l["say"]} for l in _LX]
LX_LIC = {"film": "CC-BY-4.0", "film_url": "https://creativecommons.org/licenses/by/4.0/",
          "decision": "CC BY 4.0 para películas nuevas, elegida por Yael Méndez (principal): «más libre».",
          "attribution": "Luxar Lab · æ-space · Yael Méndez · Lutheran Institute · æ://motion_pictures (CC BY 4.0)",
          "code": "GPL-3.0-or-later (tools/build.py, tools/film_luxar.py, tools/capture_luxar.py, tools/oso_card.py)",
          "voice_models": {"tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
          "ae_dude_assets": "CC BY 4.0 · æ dude · Yael Méndez · Lutheran Institute",
          "compiler": "Luxar (BSD-3-Clause, royerlab) · Loïc A. Royer · https://github.com/royerlab/luxar",
          "footage_note": "El metraje muestra la página Luxar Lab æ-space (copia local de luxar-lab/index.html). La escena la compila Luxar (BSD-3-Clause, royerlab); la película no relicencia Luxar."}
FILMS.insert(0, {
    "slug": "luxar-ae-space-es", "title": "Luxar Lab · æ-space",
    "title_alt": "El GitHub de Yael, medido el 2026-11-30, como escena 3D que se recorre en el navegador: æ (autoridad) y el tiempo son dimensiones reales, y un recibo æ-Zarr encadenado la sella. Compila Luxar; el recibo es nuestro",
    "language": "es-419", "src": LX_DIR + "/final.mp4", "created": "2026-12-01", "license": LX_LIC,
    "license_label": "CC BY 4.0 <i>(elegida por Yael: «más libre»)</i> · compilador Luxar: BSD-3-Clause (royerlab)", "poster_png": "poster.png",
    "cast": [{"id": "waetz", "credit": "voz de wætz (narración, M2 +2.0)", "voice": "waetz-es"},
             {"id": "asimov", "credit": "voz de Asimov (narración, F2 −1.5)", "voice": "asimov-es"}],
    "cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5), alternadas; los personajes no aparecen en pantalla",
    "index_cast_note": "voces de wætz (M2 +2.0) y Asimov (F2 −1.5)",
    "voices": ["waetz-es", "asimov-es"], "script": LX_SCRIPT,
    "script_note": ("Narración alternada wætz (M2 +2.0) / Asimov (F2 −1.5): tiny-voca-latam es-419 a velocidad 1.15 en CPU (tools/render.mjs), "
                    "desplazamiento de tono en semitonos con ffmpeg rubberband y recorte del silencio del sintetizador. "
                    "tts_input es lo que leyó el sintetizador (respellings como «Lúxar», «a e espéis», «guít jab», «fórks», «péiyes», «púsh», «ápstrim», «sárr», «shá, doscientos cincuenta y seis», «ókei», «Óupen sórs wer»); text.es es el subtítulo. "
                    "Guion de Hark sobre el brief de Yael; la traducción EN es de Hark, pendiente de revisión de Yael. "
                    "Cada número es de la medición del 2026-11-30 (recibo æ-zarr/1); no se re-midió. Las tres ideas de Luxar son afirmaciones de sus autores y se presentan como tales («según sus autores»)."),
    "notes": {"numbers": ("Del recibo æ-zarr/1 (luxar-lab/lab/ae_zarr_receipt.json, generado 2026-12-01 18:48 CST) sobre la medición GitHub del 2026-11-30: "
                          "436 repos (379 æ0 fork, 37 æ1 propio, 20 æ2 con Pages), 283 dueños upstream, 380 aristas de fork, 172 meses (tiempo 0–171). "
                          "Contado = listado: tools/film_luxar.py comprueba con assert cada cifra contra lab_data.json antes de dibujar."),
              "receipt": ("La escena son 42 archivos Zarr (67,473 bytes). Cada archivo tiene su sha256; en orden, cada enlace = sha256(previo + sha256 + ruta), "
                          "la cadena parte del recibo anterior del patrimonio (6803e684…4873) y la raíz es el último enlace: 62903d88…cd9f. "
                          "python3 lab/verify_ae_zarr.py imprimió «OK 42 archivos · raíz 62903d88d82149aaffff0d6c3245ca8504d04859336ad197ac3b664ed591cd9f» el 2026-12-01. "
                          "El botón «Verificar datos» de la página (visto en el metraje) comprueba otra cosa: el SHA-256 de los datos JSON incrustados (6dff8567…4307), que coincidió."),
              "footage": ("Metraje real: luxar-lab/index.html servido con python3 -m http.server y abierto en Chromium sin cabeza (Playwright) a 540×960 CSS px con device scale 2 (1080×1920), WebGL2 activo (SwiftShader). "
                          "Un reloj virtual (performance.now + requestAnimationFrame) avanza la página cuadro a cuadro (5 ticks por cuadro de 30 fps para la órbita automática) y Math.random tiene semilla. "
                          "Se usaron los controles de la propia página: deslizador «æ ≥» (0 → 1 → 2), deslizador «tiempo» (0 → 171), botón «Recibo» y «Verificar datos». Herramienta: tools/capture_luxar.py. "
                          "En la película, el barrido de tiempo se recorre más rápido al inicio (meses casi vacíos) y más lento al final; los cuadros son los capturados."),
              "luxar": ("Luxar (royerlab/luxar, BSD-3-Clause, Loïc A. Royer) compila la escena en un archivo .luxar.zarr. Sus tres ideas («compile, don't load»; «n dimensions are first class»; «represent, don't rasterize») "
                        "son afirmaciones de sus autores, traducidas por Hark. Yael tiene un fork en MYaelMendez/luxar; la película no lo modificó ni instaló luxar. «Luxar compila; el recibo es nuestro»: el recibo æ-Zarr no es parte de Luxar."),
              "ending": "Final: æ dude (línea → neón, con zumbido) y después la tarjeta final estilo Biblia del Oso con el emblema L:// del Instituto Luterano Latinoamericano y la rúbrica #opensourceware. Las dos marcas van separadas.",
              "signature": "approved_by_principal: false hasta que Yael apruebe el corte."},
    "sources": [
        {"what": "recibo æ-Zarr (esquema æ-zarr/1, autoridad HUMAN://ROOT): 42 archivos, 67,473 bytes, raíz 62903d88…cd9f encadenada desde 6803e684…4873; conteos de la medición GitHub del 2026-11-30 (436 repos: 379 æ0, 37 æ1, 20 æ2; 283 dueños; 380 aristas; 172 meses)",
         "credit": "Hark para Yael Méndez · luxar-lab/lab/ae_zarr_receipt.json + lab/verify_ae_zarr.py", "license": "dato factual"},
        {"what": "escena: luxar-lab/lab/estate_luxar.py → ae_space.luxar.zarr (repos como puntos, dueños upstream en esfera de Fibonacci radio 300, conectoma fork → upstream; dimensiones x, y, z, æ 0..2, tiempo = mes del último push) y lab_data.json",
         "credit": "Hark para Yael Méndez · Luxar Lab æ-space", "license": "datos del patrimonio GitHub de Yael"},
        {"what": "Luxar: compilador de escenas n-dimensionales a Zarr v3; sus tres ideas (compile, don't load · n dimensions are first class · represent, don't rasterize), citadas como afirmaciones de sus autores",
         "credit": "Loïc A. Royer · royerlab", "license": "BSD-3-Clause", "url": "https://github.com/royerlab/luxar"},
        {"what": "metraje: captura cuadro a cuadro de luxar-lab/index.html (Chromium sin cabeza vía Playwright, reloj virtual 30 fps, controles de la página)",
         "credit": "Hark para Yael Méndez · tools/capture_luxar.py", "license": "CC BY 4.0 con la película"},
        {"what": "æ dude: dibujo de una sola línea (picasso/ae-logo-picasso-draw.mp4, a 1.8×) y encendido neón (neon/ae-logo-neon-live.mp4, con su zumbido)",
         "credit": "æ dude · Yael Méndez · Lutheran Institute", "license": "CC BY 4.0", "url": "https://lutheraninstitute.github.io/ae-dude/"},
        {"what": "tarjeta final estilo Biblia del Oso: marco oso-marco.png, emblema L:// (L-emblema-negro.png) del Instituto Luterano Latinoamericano, rúbrica #opensourceware, EB Garamond (tools/oso_card.py)",
         "credit": "Lutheran Institute · Yael Méndez", "license": "CC BY 4.0 (con la película)"},
        {"what": "música: progresión procedural original en Mi menor (Em-C-G-D-Em-C-Am-B7sus, 76 bpm), sintetizada en Python", "credit": "L:// LAB", "license": "CC BY 4.0 (con la película)"},
        {"what": "título con esfera de línea, eje æ, esfera de dueños y aristas, cadena de 42 bloques, tarjetas de Luxar y créditos (Picasso line intelligence), PIL + ffmpeg en CPU desde lab_data.json y ae_zarr_receipt.json",
         "credit": "Hark para Yael Méndez · tools/film_luxar.py", "license": "CC BY 4.0 (imagen) · GPL-3.0-or-later (código)"},
        {"what": "tipografías: Nimbus Sans Narrow Bold (URW base35), JetBrains Mono, DejaVu Sans Bold, EB Garamond; en el metraje, Geist / Geist Mono de la página",
         "credit": "URW++ / JetBrains / DejaVu / Georg Duffner y Octavio Pardo / Vercel", "license": "AGPL-3.0 con excepción de fuentes / OFL-1.1 / licencia DejaVu / OFL-1.1 / OFL-1.1"}],
    "credits": {"direction": "Yael Méndez (principal; brief; corte sin aprobar)", "narration": ["wætz · tiny-voca-latam es-419 M2 +2.0", "Asimov · tiny-voca-latam es-419 F2 −1.5"],
                "compiler": "Luxar · Loïc A. Royer · royerlab (BSD-3-Clause) · github.com/royerlab/luxar",
                "data": "patrimonio GitHub de Yael Méndez, medido el 2026-11-30 · recibo æ-Zarr",
                "ae_dude": "æ dude © Yael Méndez · Lutheran Institute (CC BY 4.0)", "final_card": "L:// Instituto Luterano Latinoamericano · estilo Biblia del Oso",
                "build": "Hark (agente), $0: CPU, sin GPU ni servicios pagos"},
    "molt": ["🛬 brief: el GitHub de Yael como escena Luxar, con æ y el tiempo como dimensiones reales, sellada por un recibo æ-Zarr", "💧 voz: tiny-voca-latam es-419 M2 +2.0 / F2 −1.5, en CPU",
             "🦞 muda: 6 tarjetas de línea + 4 tomas reales del laboratorio (órbita, æ, tiempo, recibo) + æ dude (línea → neón) + tarjeta L:// estilo Biblia del Oso, 30 fps, 1080×1920",
             "🧶 tejido: voz + progresión con ducking + zumbido neón, −16 LUFS", "📟 recibo: este manifiesto y la raíz æ-Zarr 62903d88…cd9f; la firma del principal queda pendiente"]})

LIC = {"films": "CC-BY-SA-4.0", "code": "GPL-3.0-or-later", "decision": "pending Yael Méndez (principal)",
       "voice_models": {"tiny-voca": "Apache-2.0", "tiny-voca-es": "Apache-2.0", "tiny-voca-latam": "GPL-3.0-or-later"},
       "asimov_renders": "CERN-OHL-S-2.0 (Asimov 1 © Menlo Research)"}
RULES = ["Ninguna voz se clona sin permiso de la persona.",
         "Evidence ≠ Authority: Yael aprueba el corte final.",
         "Many agents. One principal. HUMAN://ROOT."]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def probe(p):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                                  capture_output=True, text=True).stdout)
    v = next(s for s in o["streams"] if s["codec_type"] == "video")
    return round(float(o["format"]["duration"]), 2), v["width"], v["height"], int(o["format"]["size"])

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"

def vtt(script, lang):
    out = ["WEBVTT", ""]
    for ln in script:
        if lang in ln["text"]:
            out += [str(ln["n"]), f"{ts(ln['start'])} --> {ts(ln['end'] + 0.3)}", ln["text"][lang], ""]
    return "\n".join(out)

E = html.escape
CSP = ("default-src 'self'; img-src 'self'; media-src 'self'; style-src 'self'; script-src 'self'; font-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; worker-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'")

def head(title, rel, desc):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="no-referrer">
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#f3eee3">
<title>{E(title)}</title>
<link rel="icon" href="{rel}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/sala.css">
</head>
"""

def stack(rel):
    return f'<a class="mark" href="{rel}index.html" aria-label="sala"><span class="sq y"></span><span class="sq b"></span><span class="sq g"></span><b>æ</b></a>'

def topbar(rel, right):
    return f"""<header class="top">{stack(rel)}<div class="addr"><span>æ://motion_pictures</span><span class="dot">·</span><span>molt.photos</span></div><div class="pr">&gt;_ {E(right)}</div></header>"""

INK = ('<svg class="ink" viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 30 C40 30 50 30 70 30 S100 6 115 30 S140 56 155 30 S175 4 190 30 '
       'S210 52 225 30 S250 10 262 30 S290 30 330 30 S350 2 368 30 S392 58 410 30 S432 12 446 30 S470 30 600 30"/></svg>')

def fmt(d):
    return f"{int(d // 60)}:{d % 60:04.1f}"

def build():
    cast = {
        "waetz": {"format": "ae.cast/0.1", "id": "waetz", "name": "wætz", "role": {"es": "voz raíz · la idea", "en": "root voice · the idea"},
                  "billing": "house star / host", "sheet": "waetz-model-sheet-jade.png (crop: assets/waetz.webp)",
                  "sheet_source": "/workspace/work/sheets/waetz-model-sheet-jade.png", "canon": "jade green shell, cream helmet head, black visor with cyan crescent eyes and smile, brown leather apron/overalls with stitched æ",
                  "voices": {"en": VOICES["F2-en"], "es-419": VOICES["F2-es"]}, "voice_note": VOICE_NOTE, "rights": WAETZ_SRC},
        "asimov": {"format": "ae.cast/0.1", "id": "asimov", "name": "Asimov", "role": {"es": "voz de construcción · el plan", "en": "build voice · the plan"},
                   "billing": "house star / host", "sheet": "asimov-model-sheet.png (crop: assets/asimov.webp, pose 'saluda')",
                   "sheet_source": "/workspace/work/sheets/asimov-model-sheet.png", "canon": "dark graphite shell, rounded helmet head, bone/beige forearms, shins and shoulder caps; 25-DOF humanoid; gate: human hold before acting",
                   "voices": {"en": VOICES["M2-en"], "es-419": VOICES["M2-es"]}, "voice_note": VOICE_NOTE, "rights": ASIMOV_SRC},
    }
    (ROOT / "cast").mkdir(exist_ok=True)
    for k, v in cast.items():
        (ROOT / "cast" / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n")

    index = []
    for F in FILMS:
        d = ROOT / "films" / F["slug"]; mp4 = d / "video.mp4"
        dur, w, h, size = probe(mp4); h256 = sha(mp4)
        assert h256 == sha(F["src"]), "video.mp4 differs from source " + F["src"]
        for lang in ("es", "en"):
            (d / f"captions.{lang}.vtt").write_text(vtt(F["script"], lang) + "\n")
        m = {"format": "ae.motion_picture/0.1", "slug": F["slug"], "address": f"æ://motion_pictures/{F['slug']}",
             "public_view": f"https://molt.photos/{F['slug']}", "title": F["title"], "subtitle": F["title_alt"],
             "duration": dur, "video": {"file": "video.mp4", "width": w, "height": h, "bytes": size, "container": "mp4/h264+aac"},
             "poster": "poster.jpg", "poster_png": F.get("poster_png"), "derived_from": F.get("derived_from"), "language": F["language"], "cast": F["cast"], "cast_note": F.get("cast_note"),
             "voices": [dict(VOICES[v], id=v) for v in F["voices"]], "voice_note": VOICE_NOTE,
             "captions": {"es": "captions.es.vtt", "en": "captions.en.vtt"},
             "script": F["script"], "script_note": F["script_note"], "molt": F["molt"],
             "license": F.get("license", LIC), "credits": F.get("credits"), "sha256": h256, "approved_by_principal": False,
             "receipt": {"emoji": "📟", "script": "script[] in this manifest", "voices_models": [VOICES[v]["model"] + " · " + VOICES[v]["voice"] for v in F["voices"]],
                         "sources": F["sources"], "license": F.get("license", LIC), "sha256": h256, "sha256_of": "video.mp4", "master": F.get("derived_from"),
                         "approved_by_principal": False, "principal": "Yael Méndez", "rules": RULES,
                         "created": F.get("created", CREATED), "built_by": "Hark (agent) for Yael Méndez · tools/build.py"}}
        if F.get("notes"): m["notes"] = F["notes"]
        for k in ("poster_png", "credits"):
            if m.get(k) is None: m.pop(k, None)
        (d / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
        (d / "index.html").write_text(film_page(m, F))
        index.append({"slug": F["slug"], "address": m["address"], "title": F["title"], "subtitle": F["title_alt"], "duration": dur,
                      "language": F["language"], "cast": [c["id"] for c in F["cast"]], "manifest": f"films/{F['slug']}/manifest.json",
                      "page": f"films/{F['slug']}/", "cast_note": F.get("index_cast_note") or ("voces de wætz y Asimov" if F.get("cast_note") else None), "poster": f"films/{F['slug']}/poster.jpg", "sha256": h256, "approved_by_principal": False,
                      **({"license": F["license"]["film"]} if F.get("license") else {})})
    mp = {"format": "ae.motion_pictures/0.1", "name": "æ://motion_pictures", "public": "https://molt.photos/ (DNS pending)",
          "mirror": "https://lutheraninstitute.github.io/molt-photos/", "principle": "Motion = state.",
          "states": ["🛬", "💧", "🦞", "🧶", "📟"], "house_stars": ["waetz", "asimov"], "cast": ["cast/waetz.json", "cast/asimov.json"],
          "season": 1, "films": index, "license": LIC, "rules": RULES, "updated": "2026-12-01", "cast_current": {"waetz": "M2 +2.0 (test pilot)", "asimov": "F2 −1.5 (body)", "since": "elenco-es, 2026-11-30", "source": "cli.llc; Yael"}}
    (ROOT / "motion_pictures.json").write_text(json.dumps(mp, ensure_ascii=False, indent=1) + "\n")
    (ROOT / "index.html").write_text(sala(index))
    shell = ["./", "index.html", "assets/sala.css", "assets/sala.js", "assets/icon.svg", "assets/waetz.webp", "assets/asimov.webp",
             "fonts/NimbusSansNarrow-Bold.otf", "fonts/JetBrainsMono.ttf", "motion_pictures.json", "cast/waetz.json", "cast/asimov.json"]
    for f in index:
        b = "films/" + f["slug"] + "/"
        shell += [b, b + "index.html", b + "poster.jpg", b + "manifest.json", b + "captions.es.vtt", b + "captions.en.vtt"]
    sw = (ROOT / "tools" / "sw.template.js").read_text().replace("/*SHELL*/[]", json.dumps(shell)).replace("__VER__", hashlib.sha256("".join(sha(ROOT / x) for x in ("motion_pictures.json", "assets/sala.css", "assets/sala.js", "index.html")).encode()).hexdigest()[:12])
    (ROOT / "sw.js").write_text(sw)

def sala(index):
    cards = []
    for f in index:
        cast = f.get("cast_note") or " · ".join(nm(c) for c in f["cast"])
        cards.append(f"""<a class="card" href="films/{f['slug']}/">
<span class="poster"><img src="films/{f['slug']}/poster.jpg" alt="{E(f['title'])}" loading="lazy" width="720" height="1280"></span>
<span class="meta"><span class="slug">/{E(f['slug'])}</span><span class="t{' long' if ((' ' not in f['title'] and len(f['title']) > 14) or max(len(w) for w in f['title'].split()) > 12) else ''}">{E(f['title']).replace('opensourcesince', 'opensource<wbr>since')}</span><span class="s">{E(f['subtitle'])}</span>
<span class="row"><span class="tag">{E(f['language'])}</span><span class="tag">{fmt(f['duration'])}</span><span class="tag pend">corte sin aprobar</span></span>
<span class="cast">{cast}</span></span></a>""")
    return head("æ://motion_pictures · molt.photos — la sala", "", "Sala de cine de æ://motion_pictures: wætz y Asimov presentan la primera temporada.") + f"""<body>
{topbar('', 'sala')}
<main>
<section class="hero">
<p class="kick">&gt;_ temporada 01 · la sala</p>
<h1>Motion<br>= state.</h1>
<p class="lede">Cada película es una muda: una secuencia de estados que se suelta cuadro a cuadro. Tus anfitriones esta noche:</p>
<div class="hosts">
<figure class="host"><img src="assets/waetz.webp" alt="wætz, robot jade con delantal de cuero" width="260" height="435"><figcaption><b>wætz</b><span>voz raíz · la idea</span><q>¿Qué onda? Tengo una idea.</q></figcaption></figure>
<figure class="host"><img src="assets/asimov.webp" alt="Asimov saludando" width="210" height="365"><figcaption><b>Asimov</b><span>voz de construcción · el plan</span><q>Yo propongo un plan. Tú decides.</q></figcaption></figure>
</div>
{INK}
<ol class="molt" aria-label="estados de una muda">
<li><i>🛬</i><span>llega</span></li><li><i>💧</i><span>voz</span></li><li><i>🦞</i><span>muda</span></li><li><i>🧶</i><span>teje</span></li><li><i>📟</i><span>recibo</span></li>
</ol>
</section>
<section id="cartelera">
<h2>Cartelera</h2>
<p class="sub">&gt;_ æ://motion_pictures/&lt;slug&gt; → manifiesto · molt.photos/&lt;slug&gt; → vista pública</p>
<div class="grid">
{''.join(cards)}
</div>
</section>
<section id="elenco">
<h2>Elenco</h2>
<div class="cast2">
<article class="person"><img src="assets/waetz.webp" alt="" width="260" height="435" loading="lazy"><div><h3>wætz</h3><p class="role">voz raíz · la idea</p>
<dl><dt>EN</dt><dd>tiny-voca F2 “nous girl”</dd><dt>ES</dt><dd>tiny-voca-latam es-419 F2</dd><dt>desde #ELENCO</dt><dd>M2 +2.0 · test pilot (cli.llc)</dd></dl><a class="mono" href="cast/waetz.json">cast/waetz.json</a></div></article>
<article class="person"><img src="assets/asimov.webp" alt="" width="210" height="365" loading="lazy"><div><h3>Asimov</h3><p class="role">voz de construcción · el plan</p>
<dl><dt>EN</dt><dd>tiny-voca M2 “hermes-agent”</dd><dt>ES</dt><dd>tiny-voca-latam es-419 M2</dd><dt>desde #ELENCO</dt><dd>F2 −1.5 · body (cli.llc)</dd></dl><a class="mono" href="cast/asimov.json">cast/asimov.json</a></div></article>
</div>
</section>
<section id="reglas">
<h2>Reglas</h2>
<ul class="rules">{''.join(f'<li>{E(r)}</li>' for r in RULES)}</ul>
<p class="small">Cada película lleva su recibo 📟: guion, voces y modelos, fuentes, licencia y SHA-256 del MP4.</p>
</section>
</main>
<footer>
<p>Películas: CC BY-SA 4.0 (Luxar Lab · æ-space, No empieces de cero: tu propia sala, Ola abierta: emprende, ORIGIN, ¿Aguanta æ dude?, Opensourceware since 1517, #ELENCO, #CLI🍊LLC y #opensourcesince1517: CC BY 4.0, elegida por Yael) · código: GPL-3.0 · voces: tiny-voca (Apache-2.0), tiny-voca-latam (GPL-3.0) · Asimov 1 © Menlo Research, CERN-OHL-S-2.0. <b>Licencias pendientes de la decisión de Yael.</b></p>
<p class="mono"><a href="motion_pictures.json">motion_pictures.json</a> · <a href="{REPO}">código fuente</a></p>
<p class="mono">L:// Instituto Luterano Latinoamericano · Yæl Méndez · #opensourceware</p>
</footer>
<script src="assets/sala.js"></script>
</body>
</html>
"""

def film_page(m, F):
    rel = "../../"
    rows = "".join(
        f'<li data-s="{ln["start"]}" data-e="{ln["end"]}"><button type="button" class="ln" data-seek="{ln["start"]}"><span class="tc">{fmt(ln["start"])}</span>'
        f'<span class="who {ln["character"]}">{E(nm(ln["character"]))} · {E(ln["speaker"])}</span>'
        f'<span class="tx">{E(ln["text"].get("es") or "")}</span><span class="tx en">{E(ln["text"].get("en") or "")}</span></button></li>'
        for ln in m["script"])
    voices = "".join(f'<tr><td>{E(nm(v["character"]))}</td><td>{E(v["short"])} · {E(v["voice"])}{(" “" + v["nickname"] + "”") if v.get("nickname") else ""}</td><td>{E(v["short_license"])}</td></tr>' for v in m["voices"])
    srcs = "".join(f'<li>{E(s["what"])} — {E(s["credit"])} · <i>{E(s["license"])}</i></li>' for s in F["sources"])
    molt = "".join(f"<li>{E(x)}</li>" for x in m["molt"])
    deflang = "en" if m["language"] == "en" else "es"
    cast = m.get("cast_note") or " · ".join(c["credit"] for c in m["cast"])
    return head(f"{m['title']} · æ://motion_pictures", rel, m["subtitle"]) + f"""<body class="film">
{topbar(rel, 'proyección')}
<main>
<p class="back"><a href="{rel}index.html">← sala</a></p>
<p class="kick">&gt;_ {E(m['address'])}</p>
<h1 class="ftitle{' long' if ((' ' not in m['title'] and len(m['title']) > 14) or max(len(w) for w in m['title'].split()) > 12) else ''}">{E(m['title'])}</h1>
<p class="lede">{E(m['subtitle'])} <span class="mono">· {fmt(m['duration'])} · {E(m['language'])}</span></p>
<div class="screen">
<video id="v" controls playsinline preload="metadata" poster="poster.jpg" width="{m['video']['width']}" height="{m['video']['height']}">
<source src="video.mp4" type="video/mp4">
<track kind="captions" src="captions.es.vtt" srclang="es" label="Español">
<track kind="captions" src="captions.en.vtt" srclang="en" label="English">
</video>
<div class="capbar" aria-live="polite"><span id="cap"></span></div>
<div class="cc" role="group" aria-label="subtítulos"><span class="mono">CC</span>
<button type="button" data-lang="es">ES</button><button type="button" data-lang="en">EN</button><button type="button" data-lang="off">off</button></div>
</div>
<p class="small">El cuadro ya trae títulos grabados; los subtítulos (WebVTT, del guion del manifiesto) van debajo, sin taparlos.</p>
<section>
<h2>Guion</h2>
<ol class="script" id="script" data-default="{deflang}">{rows}</ol>
<p class="small">{E(m['script_note'])}</p>
</section>
<section class="receipt" id="recibo">
<h2>📟 Recibo</h2>
<p class="pend big">approved_by_principal: false — Evidence ≠ Authority: Yael aprueba el corte final.</p>
<dl class="kv">
<dt>sha-256 · video.mp4</dt><dd class="hash">{m['sha256']}</dd>
{('<dt>máster</dt><dd>' + E(F["derived_from"]["file"]) + ' · sha-256 <span class="hash">' + F["derived_from"]["sha256"] + '</span><br>' + E(F["derived_from"]["change"]) + '</dd>') if F.get("derived_from") else ''}
<dt>duración</dt><dd>{m['duration']} s · {m['video']['width']}×{m['video']['height']} · {m['video']['bytes']:,} bytes</dd>
<dt>elenco</dt><dd>{E(cast)}</dd>
<dt>licencia película</dt><dd>{F.get("license_label", "CC BY-SA 4.0 <i>(pendiente de Yael)</i>")}</dd>
<dt>licencia código</dt><dd>GPL-3.0-or-later</dd>
</dl>
<h3>Voces y modelos</h3>
<div class="tw"><table><tr><th>personaje</th><th>modelo · voz</th><th>licencia</th></tr>{voices}</table></div>
<p class="small">{E(VOICE_NOTE)} Ninguna voz se clona sin permiso de la persona.</p>
<h3>Fuentes</h3><ul class="srcs">{srcs}</ul>
<h3>Muda</h3><ol class="moltlist">{molt}</ol>
<p class="mono"><a href="manifest.json">manifest.json</a> · <a href="video.mp4" download>video.mp4</a>{(' · <a href="' + F["poster_png"] + '">poster.png</a>') if F.get("poster_png") else ''} · <a href="captions.es.vtt">es.vtt</a> · <a href="captions.en.vtt">en.vtt</a></p>
</section>
</main>
<footer><p class="mono">Many agents. One principal. HUMAN://ROOT.</p></footer>
<script src="{rel}assets/sala.js"></script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
    print("built")
