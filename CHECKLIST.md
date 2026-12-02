# Checklist por película

**Película:** `<slug>` · **Fecha:** YYYY-MM-DD · **Agente:**

## Guion
- [ ] Historia confirmada con Yael (una pregunta si era ambigua)
- [ ] Líneas alternadas wætz (M2 +2.0) / Asimov (F2 −1.5)
- [ ] Cada cifra con URL y fecha de medición; «según sus autores» en afirmaciones de terceros; leyendas marcadas
- [ ] Ortografía fonética en `say` para palabras en inglés
- [ ] Nada que venda a estudiantes

## Producción
- [ ] Voces en CPU (tiny-voca-latam), sin clonar voces
- [ ] Final: æ dude Picasso → neón con zumbido → tarjeta L:// Oso con `#TAG` (marcas separadas)
- [ ] 1080×1920, 30 fps, 45–60 s
- [ ] −16 LUFS (±1), audio no silencioso
- [ ] MP4 ≤ ~3 MB
- [ ] `tools/check_film.py` todo PASS

## Revisión
- [ ] Hoja de contactos: sin desbordes, sin erratas, acentos Ú Ñ Æ «» bien
- [ ] Lectura con reconocimiento de voz coincide con el guion
- [ ] Subtítulos ES y EN (EN marcado para revisión de Yael)
- [ ] Manifiesto `ae.motion_picture/0.1` con créditos, fuentes, sha256, `approved_by_principal: false`, licencia CC BY 4.0

## Publicación (solo LutheranInstitute/molt-photos)
- [ ] `films/<slug>/` completo (video, póster png/jpg, 2 VTT, manifiesto)
- [ ] Primera en `motion_pictures.json` y en la cartelera
- [ ] Versión del service worker cambiada
- [ ] SHA de cada archivo remoto = local; Pages 200; captura a 390 px sin scroll horizontal
- [ ] Este repo: `films/registry.json`, tabla del README, `films/PENDING.md`
- [ ] $0 gastado; nada publicado fuera del repo
