# OráculoENURM

Qué áreas y asignaturas caerán en el ENURM 2027 (Examen Nacional Único para Aspirantes a Residencias Médicas, República Dominicana), estimado a partir de los exámenes que publica la Facultad de Ciencias de la Salud de la UASD. Incluye simulacros con preguntas reales, un temario con la Guía Temática oficial y un generador de preguntas nuevas revisadas por varios agentes de IA. Es una aplicación web de un solo fichero.

**Usar la app:** https://campusia-uasd.github.io/oraculoenurm/
**DOI:** [10.5281/zenodo.25179078](https://doi.org/10.5281/zenodo.25179078)
**Mapa del temario:** https://campusia-uasd.github.io/oraculoenurm/temario/
**Idiomas:** español (por defecto), inglés y portugués (`?lang=en`, `?lang=pt`). Las preguntas del ENURM se muestran siempre en español.

Es una réplica de [OráculoMIR](https://fborrasumh.github.io/oraculomir/) adaptada al ENURM.

## El ENURM, tal como lo modela la app

- **100 preguntas** de 4 opciones (a-d). El simulacro va a 72 s por pregunta (120 minutos).
- **Cinco áreas de 20 preguntas, en bloques fijos.** En todos los ENURM publicados (2016-2026) las preguntas 1-20 son de Ciencias básicas, 21-40 de Pediatría, 41-60 de Obstetricia y Ginecología, 61-80 de Medicina interna y 81-100 de Cirugía general. Lo que varía cada año es el reparto **dentro** de cada área.
- **Nota sobre 100.** Hace falta un mínimo de **60** para concursar a una plaza (Ministerio de Salud Pública).
- **Supuesto:** los fallos no restan, porque la UASD no publica ninguna penalización. Si se confirma otra regla, basta con cambiar `PENAL` en `src/nucleo.js`.
- **Fecha estimada: domingo 28 de febrero de 2027.** La UASD aún no la ha anunciado (inscripción del 20-11-2026 al 31-01-2027). El ENURM se hizo el 3-3-2024, el 2-3-2025 y el 1-3-2026. Cuando se publique la fecha, se cambia `FECHA_MIR` en `src/nucleo.js`.
- Cada pregunta del ENURM cita su **libro de referencia** (Nelson, Williams, Harrison, Sabiston…). La app lo muestra al corregir.

## Qué hace

1. **Predicción por área y asignatura** (36 asignaturas en las 5 áreas): media ponderada con semivida de 4 años y la mitad de la tendencia, con un intervalo del 80 %.
2. **Cuánto fiarse:** validación a ciegas de los últimos exámenes frente a «repetir el año anterior» y «media de todos los años». Con nueve exámenes ya se puede: la app lo dice y, si no mejora a las referencias, recomienda usar la predicción como orden de prioridad dentro de cada área.
3. **Simulacro probable**, gratis y sin clave: preguntas reales en la proporción prevista, nota sobre 100 y línea de 60.
4. **Reto diario** de 10 preguntas, igual para todo el mundo (día de Santo Domingo), con racha y resultado en emojis.
5. **Generador con un panel de cinco agentes**, con la clave de IA de cada persona: redactor, dos resolutores a ciegas, Contradictor y Lista de control, más comprobaciones por código. El redactor usa la bibliografía de la Guía Temática y el contexto dominicano.
6. **Examen ENURM 2027 completo con IA** (25, 50 o 100 preguntas), como simulacro y exportable a Word y Moodle.
7. **«¿Por qué?»** en cada pregunta: la IA explica la respuesta publicada, apoyándose en el libro que cita el examen, y no la cambia.
8. **Mi estudio:** repaso espaciado, plan «dónde ganas más puntos», nota prevista con la línea de 60, tarjetas del temario.
9. **Banco y exámenes:** el ENURM de un año completo (`?anio=2026`, o `?anio=2021-B` para otro modelo) y un buscador.
10. **Temario:** los **302 temas de la Guía Temática oficial 2026** (FCS-UASD), cada uno con sus contenidos, lo que preguntaron los ENURM publicados (un hecho por pregunta, con su cita) y tarjetas. Mapa interactivo en `temario/`.
11. **Avisar de un error** desde cada pregunta (incidencia de GitHub ya rellenada), instalable y sin conexión.

## Datos que hay ahora

| Año | Origen | Preguntas | Respuesta | Comprobación |
|---|---|---|---|---|
| 2016 | Copia archivada (web.archive.org) del PDF oficial de fcsuasd.net | 100 | Negrita y rojo | — |
| 2017 | Copia archivada del PDF oficial | 100 | Opción en rojo | — |
| 2018 | Copia archivada del PDF oficial | 100 | Opción en rojo | — |
| 2021 | Copias archivadas, modelos A, B y C (preguntas distintas) | 298 | Opción resaltada en amarillo | — |
| 2022 | Copias archivadas, modelos A, B, C y D (D repite casi todo) | 301 | Opción resaltada en amarillo | 2 preguntas sin respuesta legible |
| 2023 | Copia archivada del PDF oficial y hojas «PATRON» | 100 | Opción en negrita | 94/94 iguales a la hoja PATRON A (6 filas ilegibles) |
| 2024 | fcsuasd.net: versiones A-E, versión «referencias», hojas «PATRON A-E» | 100 | Opción resaltada en amarillo | 100/100 igual a la hoja PATRON A; 97 iguales y 0 distintas frente a la negrita de «referencias»; las versiones B-E dan la misma respuesta |
| 2025 | fcsuasd.net: versiones A-E | 100 | Opción resaltada en amarillo | Las versiones B-E dan la misma respuesta |
| 2026 | fcsuasd.net: versiones A-E | 100 | Opción resaltada en amarillo | Las versiones B-E dan la misma respuesta |

- **Total:** 1299 preguntas oficiales de nueve exámenes. No hay copias de 2019 ni 2020.
- **Modelos:** en 2021 y 2022 cada modelo tenía preguntas distintas. Todas están en el banco; la predicción cuenta solo el modelo A, para que cada año pese lo mismo (100 preguntas).
- **Copias archivadas:** son los PDF que la propia Facultad publicó, guardados por web.archive.org (fecha de captura en `data/raw/<año>/origen.json`). La app lo indica en cada pregunta. El texto sale de PDF antiguos: unas pocas preguntas de casos encadenados quedan sin el caso clínico completo.
- **Clasificación:** la asignatura de cada pregunta la puso Claude (Opus 5.5) leyendo el enunciado, la respuesta y el libro citado, siempre dentro del área de su bloque (`data/clasificacion_ia.json`). Se puede corregir a mano.
- **Notas:** 39 respuestas publicadas son discutibles o están redactadas de forma confusa. La app no cambia la respuesta: muestra una nota (`data/notas.json`).

## Flujo de datos

**Actions → «Datos ENURM» → Run workflow** (`.github/workflows/datos-enurm.yml`):

1. `scripts/enurm_fetch.py` lee `fcsuasd.net/examen.php`, recoge los PDF de los ENURM y los guarda en `data/raw/<año>/`.
2. `scripts/enurm_datos.py` toma la versión A, separa preguntas, opciones y bibliografía, lee la opción resaltada y la coteja con la hoja PATRON (`data/raw/<año>/patrones.json`, leída con `scripts/enurm_patrones.py`), con la versión «referencias» y con las demás versiones. Escribe `data/enurm.json` y `data/informe.md`.
3. `scripts/temario_fuente.py` y `scripts/temario_build.py` regeneran el temario.

Cuando la UASD publique el ENURM 2027, basta con lanzar el flujo.

## Lo que no hace

- No predice preguntas concretas.
- Con 100 preguntas por examen, cada asignatura tiene pocas por año: la predicción por asignatura es orientativa. El reparto por áreas (20 por área) ha sido idéntico en los nueve exámenes.
- Que el panel apruebe una pregunta generada no garantiza que sea correcta.
- Herramienta independiente, sin relación con la UASD, el Consejo Nacional de Residencias Médicas ni el Ministerio de Salud Pública.

## Desarrollo y pruebas

```bash
python3 scripts/i18n_fuente.py   # diccionarios en/pt
python3 build.py                 # monta index.html
node tests/test_nucleo.js        # lógica pura
python3 tests/test_datos.py      # extractor y banco
python3 tests/smoke_test.py      # app en Chromium con IA simulada
```

Licencia MIT · Fernando Borrás Rocher (ORCID 0000-0002-5519-4573), Universidad Miguel Hernández de Elche, y Jorge Asjana David, cirujano de la Universidad Autónoma de Santo Domingo (UASD), que acepta la licencia MIT.
