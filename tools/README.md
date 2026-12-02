# tools/

| Script | Qué hace | Entradas |
|---|---|---|
| `vo_render.mjs` | Voces TTS es-419 en CPU (tiny-voca-latam) | `TINY_VOCA_RENDER` env, `FILM_DIR` |
| `voices.py` | Tono del elenco (lee `cast.json`) + recorte de silencios | `FILM_DIR` |
| `loudness.sh` | Mezcla a −16 LUFS (ganancia + limitador) | in, out, dB |
| `encode.sh` | x264 en dos pasadas, ≤ ~3 MB | picture, wav, out, kbps, dur |
| `check_film.py` | Verifica la especificación (tamaño, fps, duración, bytes, LUFS, silencio, VTT, sha256) | mp4, vtts |
| `contact_sheet.py` | Hoja de contactos de N cuadros | mp4, png |
| `asr_check.py` | Lectura con faster-whisper | wav/mp4 |
| `oso_card.py` | Tarjeta final L:// estilo Biblia del Oso | `#TAG`, out; `AE_ASSETS` opcional |
| `film_luxar.py` | Película de referencia completa (escenas, línea de tiempo, final, audio) | `AE_WORK` |
| `capture_luxar.py` | Captura cuadro a cuadro de una página web con Playwright | OUTDIR, URL |
| `build.py` | Constructor estático de molt-photos (manifiestos, VTT, páginas, sala, sw.js) | `AE_WORK`; se corre desde la raíz de molt-photos |
| `sw.template.js` | Plantilla del service worker de la sala | — |
| `gh_composio.py` | Una llamada a una herramienta GitHub de Composio | `COMPOSIO_MCP_URL` |
| `push_repo.py` | Sube archivos en lotes (commit múltiple, base64) | OWNER/REPO, dir, msg |
| `verify_remote.py` | Compara SHA de blobs local vs remoto | OWNER/REPO, dir |

## Rutas (fork-safe)
Ningún script nuevo tiene rutas fijas. Los tres copiados de molt-photos leen el taller desde **`AE_WORK`** (por defecto `~/ae-work`), con esta estructura:
```
$AE_WORK/film/<slug>/     script.json, vo/, salidas
$AE_WORK/ae-dude/         clon de LutheranInstitute/ae-dude (picasso/, neon/, fonts/NimbusSansNarrow-Bold.otf)
$AE_WORK/luxar-lab/       metraje y lab_data.json de Luxar Lab (solo film_luxar.py)
$AE_WORK/fonts/JBM.ttf    JetBrains Mono
```
Lo que queda documentado: `build.py` contiene texto descriptivo que menciona `/workspace/work/…` dentro de manifiestos históricos (líneas de notas y `sheet_source`); no son rutas que se abran. `build.py` además genera las 12 películas existentes y necesita sus carpetas de taller: en un fork sirve como referencia, no se ejecuta tal cual. `film_luxar.py` usa `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` (paquete fonts-dejavu del sistema).

## Licencias
Scripts nuevos: MIT. `build.py`, `film_luxar.py`, `capture_luxar.py` y `sw.template.js` son copias de molt-photos y conservan su encabezado GPL-3.0-or-later.
