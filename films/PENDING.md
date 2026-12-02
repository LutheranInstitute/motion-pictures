# Pendiente de Yael · Awaiting Yael

Verificado contra los manifiestos de `LutheranInstitute/molt-photos` el 2026-12-01 (CST). **Las 12 películas de la sala tienen `approved_by_principal: false`.** Nadie cambia ese valor salvo con el sí de Yael (Evidence ≠ Authority).

## Aprobaciones pedidas expresamente
| Película | Fecha | Estado |
|---|---|---|
| [ola-abierta-emprende-es](https://lutheraninstitute.github.io/molt-photos/films/ola-abierta-emprende-es/) · Ola abierta: emprende | 2026-12-01 | sin aprobar |
| [tu-sala-es](https://lutheraninstitute.github.io/molt-photos/films/tu-sala-es/) · No empieces de cero: tu propia sala | 2026-12-01 | sin aprobar |
| [luxar-ae-space-es](https://lutheraninstitute.github.io/molt-photos/films/luxar-ae-space-es/) · Luxar Lab · æ-space | 2026-12-01 | sin aprobar |
| [origin-flight-es](https://lutheraninstitute.github.io/molt-photos/films/origin-flight-es/) · ORIGIN · æ://🛩️ (la película de origen) | 2026-12-01 | sin aprobar |
| [opensourceware-since-1517-es](https://lutheraninstitute.github.io/molt-photos/films/opensourceware-since-1517-es/) · Opensourceware since 1517 | 2026-12-01 | sin aprobar |
| [aguanta-ae-dude-es](https://lutheraninstitute.github.io/molt-photos/films/aguanta-ae-dude-es/) · ¿Aguanta æ dude? | 2026-12-01 | sin aprobar |
| [clillc-es](https://lutheraninstitute.github.io/molt-photos/films/clillc-es/) · #CLI🍊LLC | 2026-11-30 | sin aprobar |

Las otras cinco (elenco-es, opensourcesince1517-es, waetz-asimov-01-es, waetz-asimov-01-en, laboratorio-de-voz-es) también están sin aprobar.

## Otros pendientes
- **el-nodo-916.mp4**: existe en el taller, **no está publicado** en la sala. Espera decisión.
- **Subtítulos EN de luxar-ae-space-es**: la traducción es de Hark; falta la revisión de Yael. (Lo mismo vale para el EN de todas las películas.)
- **Elenco en fichas viejas**: `cast/waetz.json` y `cast/asimov.json` de molt-photos aún describen el elenco anterior (wætz = F2). El elenco vigente está en [`cast.json`](../cast.json). Solo se reporta.
- **Licencias inconsistentes (solo se reporta, no se cambió nada):**
  - waetz-asimov-01-es, waetz-asimov-01-en y laboratorio-de-voz-es: **CC BY-SA 4.0**, con `decision: pending` en el manifiesto.
  - Las otras nueve: **CC BY 4.0** («más libre», elegida por Yael el 2026-11-30).
  - El código de molt-photos (`tools/`, `sw.js`, `index.html`) está bajo **GPL-3.0-or-later**, mientras que la regla para código nuevo es **MIT** (este repo es MIT). Tres scripts copiados aquí desde molt-photos (`tools/build.py`, `tools/film_luxar.py`, `tools/capture_luxar.py`) conservan su encabezado GPL.
