# æ://motion_pictures · seguimiento

Todo lo que un agente necesita para dar seguimiento a las películas *motion picture* de Yael Méndez y del Instituto Luterano Latinoamericano (L://): cómo nace una película, el elenco, la marca, las herramientas, el registro y lo que espera aprobación.

> Make something agents want. · Evidence ≠ Authority: la supervisión informa, el humano decide.

## La sala
- **Sala (GitHub Pages):** https://lutheraninstitute.github.io/molt-photos/ — dominio previsto `molt.photos` (DNS aún sin apuntar).
- **Repo de la sala:** [LutheranInstitute/molt-photos](https://github.com/LutheranInstitute/molt-photos). Ahí viven los videos, pósters, subtítulos y manifiestos. **Este repo no guarda MP4**: enlaza a la sala.
- Formato vertical 9:16, 1080×1920, 30 fps, ~1 minuto, en español con subtítulos ES + EN. Narran **wætz** y **Asimov**; cierra el **æ dude** en neón y luego la tarjeta **L://** al estilo Biblia del Oso.

## Cómo nace una película
1. Yael pide una historia (si es ambigua, el agente hace una sola pregunta con la historia probable).
2. Un agente escribe el guion ([`templates/script.template.json`](templates/script.template.json)): líneas alternadas wætz/Asimov, cada cifra con fuente y fecha.
3. Voces en CPU con tiny-voca-latam ([`tools/vo_render.mjs`](tools/vo_render.mjs) → [`tools/voices.py`](tools/voices.py)).
4. Imagen en línea Picasso + metraje real si lo hay (ejemplo completo: [`tools/film_luxar.py`](tools/film_luxar.py), [`tools/capture_luxar.py`](tools/capture_luxar.py)).
5. Final: æ dude (línea Picasso → neón con zumbido) y tarjeta L:// ([`tools/oso_card.py`](tools/oso_card.py)).
6. Mezcla a −16 LUFS, codificación ≤ ~3 MB, comprobaciones ([`CHECKLIST.md`](CHECKLIST.md)).
7. Se publica **solo** en molt-photos con `approved_by_principal: false`. Yael aprueba el corte final.

Guía completa para agentes: **[AGENTS.md](AGENTS.md)**. Elenco: [`cast.json`](cast.json). Marca: [`brand.json`](brand.json). Registro: [`films/registry.json`](films/registry.json). Pendientes: [`films/PENDING.md`](films/PENDING.md).

## Cartelera (49 películas, 22 aprobadas · verificado 2027-01-01)
| Película | Título | Fecha | Duración | Licencia | Estado |
|---|---|---|---|---|---|
| [zacapamericana-01-ruta-al-atlantico](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-01-ruta-al-atlantico/) | Zacapamericana · Ep. 01 · Ruta al Atlántico | 2026-12-28 | 64.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [zacapamericana-02-ruta-sinozacapaneca](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-02-ruta-sinozacapaneca/) | Zacapamericana · Ep. 02 · Ruta sinozacapaneca | 2026-12-28 | 53.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [zacapamericana-03-japoneco-zacapones-tokio](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-03-japoneco-zacapones-tokio/) | Zacapamericana · Ep. 03 · Japoneco Zacapones · Tokio | 2026-12-28 | 49.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [zacapamericana-04-santorini](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-04-santorini/) | Zacapamericana · Ep. 04 · Santorini · El último escalón | 2026-12-28 | 49.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [zacapamericana-05-puente-de-coronado](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-05-puente-de-coronado/) | Zacapamericana · Ep. 05 · Llegando al puente de Coronado | 2026-12-28 | 47.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [zacapamericana-06-la-luz-que-llevamos](https://lutheraninstitute.github.io/molt-photos/films/zacapamericana-06-la-luz-que-llevamos/) | Zacapamericana · Ep. 06 · La luz que llevamos | 2026-12-28 | 60.0 s | MIT (Space; por confirmar) | ✅ aprobada |
| [todo-lo-que-puedo-es](https://lutheraninstitute.github.io/molt-photos/films/todo-lo-que-puedo-es/) | Todo lo que yo puedo, tú puedes · OSW para empezar | 2027-01-01 | 61.0 s | CC BY 4.0 | ⏳ sin aprobar · film maestro · HTML vivo · voces · música Tristán · Orbit (Wagner, arr. Yæl Méndez) · es-419 · EN de Hark |
| [danubio-azul-orbit](https://lutheraninstitute.github.io/molt-photos/films/danubio-azul-orbit/) | El Danubio azul · Orbit | 2027-01-01 | 73.7 s | CC BY 4.0 | ⏳ sin aprobar (publicación OK «También se agrega al instituto») · reel musical · Strauss Op. 314 arr. Yæl Méndez · VSCO 2 CE CC0 · scoræ · cues EN de Hark |
| [sixteen-dots](https://lutheraninstitute.github.io/molt-photos/films/sixteen-dots/) | Sixteen Dots | 2027-01-01 | 70.0 s | CC BY 4.0 | ⏳ sin aprobar (publicación OK «Si 👏») · reel musical · instrumental · scoræ · cues EN de Hark |
| [scorae-es](https://lutheraninstitute.github.io/molt-photos/films/scorae-es/) | scoræ · partitura hecha de código | 2027-01-01 | 60.5 s | CC BY 4.0 | ✅ aprobada («Todo», 2027-01-01) · HTML vivo · voces · banda sonora scoræ · es-419 · EN revisada |
| [osw-04-conversa-es](https://lutheraninstitute.github.io/molt-photos/films/osw-04-conversa-es/) | OSW · 04 · Conversá | 2026-12-31 | 60.0 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · Serie OSW 04 |
| [osw-03-forkea-en-github-es](https://lutheraninstitute.github.io/molt-photos/films/osw-03-forkea-en-github-es/) | OSW · 03 · Forkeá en GitHub | 2026-12-31 | 60.0 s | CC BY 4.0 | ✅ aprobada («Listo para distribuir.», 2026-12-31) · HTML vivo · voces · Serie OSW 03 · EN de Hark |
| [privateclient-ai-es](https://lutheraninstitute.github.io/molt-photos/films/privateclient-ai-es/) | PrivateClient.ai · pc:// | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · es-419 |
| [privateclient-ai-en](https://lutheraninstitute.github.io/molt-photos/films/privateclient-ai-en/) | PrivateClient.ai · pc:// | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · en |
| [privateclient-ai-pt](https://lutheraninstitute.github.io/molt-photos/films/privateclient-ai-pt/) | PrivateClient.ai · pc:// | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · pt-BR |
| [ael-net-es](https://lutheraninstitute.github.io/molt-photos/films/ael-net-es/) | æl.net · la puerta de entrada común | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · es-419 |
| [ael-net-en](https://lutheraninstitute.github.io/molt-photos/films/ael-net-en/) | æl.net · the common front door | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · en |
| [ael-net-pt](https://lutheraninstitute.github.io/molt-photos/films/ael-net-pt/) | æl.net · a porta de entrada comum | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · pt-BR |
| [iaamano-com-es](https://lutheraninstitute.github.io/molt-photos/films/iaamano-com-es/) | iaamano.com · IA a Mano | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · es-419 |
| [iaamano-com-en](https://lutheraninstitute.github.io/molt-photos/films/iaamano-com-en/) | iaamano.com · IA a Mano | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · en |
| [iaamano-com-pt](https://lutheraninstitute.github.io/molt-photos/films/iaamano-com-pt/) | iaamano.com · IA a Mano | 2027-01-01 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces · pt-BR |
| [ae-store-es](https://lutheraninstitute.github.io/molt-photos/films/ae-store-es/) | æ.store · agency://intention | 2027-01-01 | 60.5 s | CC BY 4.0 | ✅ aprobada («Todo», 2027-01-01; corte nuevo con banda sonora scoræ; el anterior tenía «I saw all 6 approved») · HTML vivo · voces · es-419 · EN revisada |
| [ae-store-en](https://lutheraninstitute.github.io/molt-photos/films/ae-store-en/) | æ.store · agency://intention | 2027-01-01 | 60.5 s | CC BY 4.0 | ✅ aprobada («I saw all 6 approved», 2027-01-01) · HTML vivo · voces · en · EN/PT revisadas |
| [ae-store-pt](https://lutheraninstitute.github.io/molt-photos/films/ae-store-pt/) | æ.store · agency://intention | 2027-01-01 | 60.5 s | CC BY 4.0 | ✅ aprobada («I saw all 6 approved», 2027-01-01) · HTML vivo · voces · pt-BR · EN/PT revisadas |
| [llm-store-es](https://lutheraninstitute.github.io/molt-photos/films/llm-store-es/) | llm.store · la tienda para .llm | 2026-12-31 | 60.5 s | CC BY 4.0 | ✅ aprobada («I saw all 6 approved», 2027-01-01) · HTML vivo · voces · es-419 · EN/PT revisadas |
| [llm-store-en](https://lutheraninstitute.github.io/molt-photos/films/llm-store-en/) | llm.store · the store for .llm | 2026-12-31 | 60.5 s | CC BY 4.0 | ✅ aprobada («I saw all 6 approved», 2027-01-01) · HTML vivo · voces · en · EN/PT revisadas |
| [llm-store-pt](https://lutheraninstitute.github.io/molt-photos/films/llm-store-pt/) | llm.store · a loja para .llm | 2026-12-31 | 60.5 s | CC BY 4.0 | ✅ aprobada («I saw all 6 approved», 2027-01-01) · HTML vivo · voces · pt-BR · EN/PT revisadas |
| [nuestro-2026-es](https://lutheraninstitute.github.io/molt-photos/films/nuestro-2026-es/) | Nuestro 2026 · De octubre a diciembre | 2026-12-31 | 60.6 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces |
| [bucle-ae-es](https://lutheraninstitute.github.io/molt-photos/films/bucle-ae-es/) | EL BUCLE æ · Muchos agentes. Un principal. | 2026-12-30 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces |
| [attentionisallyouneed-en](https://lutheraninstitute.github.io/molt-photos/films/attentionisallyouneed-en/) | #attentionisallyouneed — American Engineering | 2026-12-28 | 38.0 s | CC BY 4.0 (por confirmar) | ✅ aprobada · HTML vivo · film de Yael |
| [empieza-sobre-nuestros-hombros-es](https://lutheraninstitute.github.io/molt-photos/films/empieza-sobre-nuestros-hombros-es/) | Empieza sobre nuestros hombros · Agent Connect | 2026-12-30 | 60.5 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo · voces |
| [osw-02-duplica-un-space-es](https://lutheraninstitute.github.io/molt-photos/films/osw-02-duplica-un-space-es/) | OSW · 02 · Duplicá un Space | 2026-12-28 | 60.0 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo |
| [osw-01-hombros-de-gigantes-es](https://lutheraninstitute.github.io/molt-photos/films/osw-01-hombros-de-gigantes-es/) | OSW · sobre hombros de gigantes | 2026-12-28 | 60.0 s | CC BY 4.0 | ⏳ sin aprobar · HTML vivo |
| [telefono-enchiridion-2027-es](https://lutheraninstitute.github.io/molt-photos/films/telefono-enchiridion-2027-es/) | Usar el teléfono como enchiridion en 2027 | 2026-12-28 | 60.53 s | CC BY 4.0 | ⏳ sin aprobar |
| [conectados-instituto-es](https://lutheraninstitute.github.io/molt-photos/films/conectados-instituto-es/) | Conectados · Instituto Luterano | 2026-12-28 | 58.23 s | CC BY 4.0 | ⏳ sin aprobar |
| [aprender-computacion-2027-es](https://lutheraninstitute.github.io/molt-photos/films/aprender-computacion-2027-es/) | ¿Cómo aprender computación en 2027? | 2026-12-28 | 60.47 s | CC BY 4.0 | ⏳ sin aprobar |
| [iaamano-es](https://lutheraninstitute.github.io/molt-photos/films/iaamano-es/) | IA a Mano ✍️ · un pasaje a la vez | 2026-12-28 | 60.47 s | CC BY 4.0 | ⏳ sin aprobar |
| [luxar-ae-space-es](https://lutheraninstitute.github.io/molt-photos/films/luxar-ae-space-es/) | Luxar Lab · æ-space | 2026-12-01 | 59.2 s | CC BY 4.0 | ✅ aprobada |
| [tu-sala-es](https://lutheraninstitute.github.io/molt-photos/films/tu-sala-es/) | No empieces de cero: tu propia sala | 2026-12-01 | 60.73 s | CC BY 4.0 | ✅ aprobada |
| [ola-abierta-emprende-es](https://lutheraninstitute.github.io/molt-photos/films/ola-abierta-emprende-es/) | Ola abierta: emprende | 2026-12-01 | 60.46 s | CC BY 4.0 | ✅ aprobada |
| [origin-flight-es](https://lutheraninstitute.github.io/molt-photos/films/origin-flight-es/) | ORIGIN · æ://🛩️ | 2026-12-01 | 61.08 s | CC BY 4.0 | ✅ aprobada |
| [aguanta-ae-dude-es](https://lutheraninstitute.github.io/molt-photos/films/aguanta-ae-dude-es/) | ¿Aguanta æ dude? | 2026-12-01 | 60.12 s | CC BY 4.0 | ✅ aprobada |
| [opensourceware-since-1517-es](https://lutheraninstitute.github.io/molt-photos/films/opensourceware-since-1517-es/) | Opensourceware since 1517 | 2026-12-01 | 58.3 s | CC BY 4.0 | ✅ aprobada |
| [elenco-es](https://lutheraninstitute.github.io/molt-photos/films/elenco-es/) | #ELENCO | 2026-11-30 | 54.43 s | CC BY 4.0 | ⏳ sin aprobar |
| [clillc-es](https://lutheraninstitute.github.io/molt-photos/films/clillc-es/) | #CLI🍊LLC | 2026-11-30 | 59.77 s | CC BY 4.0 | ✅ aprobada |
| [opensourcesince1517-es](https://lutheraninstitute.github.io/molt-photos/films/opensourcesince1517-es/) | #opensourcesince1517 | 2026-11-30 | 59.69 s | CC BY 4.0 | ⏳ sin aprobar |
| [waetz-asimov-01-es](https://lutheraninstitute.github.io/molt-photos/films/waetz-asimov-01-es/) | wætz & Asimov · 01 | 2026-11-29 | 23.5 s | None | ⏳ sin aprobar |
| [waetz-asimov-01-en](https://lutheraninstitute.github.io/molt-photos/films/waetz-asimov-01-en/) | wætz & Asimov · 01 (EN) | 2026-11-29 | 23.5 s | None | ⏳ sin aprobar |
| [laboratorio-de-voz-es](https://lutheraninstitute.github.io/molt-photos/films/laboratorio-de-voz-es/) | Laboratorio de voz abierto | 2026-11-29 | 48.73 s | None | ⏳ sin aprobar |

Sin publicar: `el-nodo-916.mp4` (en el taller). Proponer una película nueva: plantilla de issue **Nueva película**.

## Estructura
```
AGENTS.md            guía operativa para cualquier agente
CHECKLIST.md         lista por película
cast.json            tarjetas de entidad: wætz, Asimov, æ dude, L://, Casiodoro
brand.json           colores, fuentes, tarjeta final, especificación
films/registry.json  todas las películas con su estado
films/PENDING.md     lo que espera a Yael
templates/           guion y manifiesto
tools/               scripts reutilizables (ver tools/README.md)
assets/              marcas pequeñas y fuentes EB Garamond
```

## Licencias y créditos
- **Código** (`tools/`, plantillas): MIT, ver [LICENSE](LICENSE). Excepción: `tools/build.py`, `tools/film_luxar.py`, `tools/capture_luxar.py` y `tools/sw.template.js` son copias de molt-photos y conservan su encabezado GPL-3.0-or-later.
- **Contenido** (películas, textos de este repo, tarjetas, imágenes de marca): **CC BY 4.0** — atribución «Yael Méndez · Lutheran Institute». Las tres primeras películas de la sala siguen en CC BY-SA 4.0 (ver PENDING).
- **æ dude** © Yael Méndez · Lutheran Institute, CC BY 4.0 ([LutheranInstitute/ae-dude](https://github.com/LutheranInstitute/ae-dude)).
- **EB Garamond** — The EB Garamond Project Authors, SIL Open Font License 1.1 ([`assets/fonts/OFL.txt`](assets/fonts/OFL.txt)).
- **Luxar** — Loïc A. Royer · royerlab, BSD-3-Clause ([github.com/royerlab/luxar](https://github.com/royerlab/luxar)); compiló la escena de *Luxar Lab · æ-space*.
- **Voces** — tiny-voca-latam (GPL-3.0; modelo base tiny-voca-es Apache-2.0). Voces sintéticas incluidas en modelos abiertos; no se clonó la voz de ninguna persona.
- El formato de `cast.json` se inspira en la «entity memory» de [Agentic LongLive](https://nvlabs.github.io/LongLive/Agentic-LongLive/) (NVlabs), según sus autores; no se usa su código.

*Cinco siglos de herencia educativa luterana, al encuentro de la era agéntica.* — L://
