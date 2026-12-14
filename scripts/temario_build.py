#!/usr/bin/env python3
"""OráculoENURM · temario construido a partir de los exámenes oficiales.

Lee temario/fuente/<asig>.json (temas, hechos citados y asignación de cada pregunta a un tema)
y genera, para cada tema, temario/<asig>/<tema>.md con su tira de años en SVG, más temario/temas.json
(datos del mapa) y temario/README.md (índice).

La previsión 2027 de cada asignatura es la misma de la app (src/nucleo.js, función predice).
La previsión de un tema reparte la de su asignatura según el peso del tema, con la misma semivida de 4 años.

    python3 scripts/temario_build.py
"""
import json, pathlib, subprocess

R = pathlib.Path(__file__).resolve().parent.parent
T = R / 'temario'
ANIOS = []   # años con examen publicado; se leen de data/enurm.json
PRINC = lambda q: not q.get('modelo') or q['modelo'] == 'A'   # en 2021 y 2022 cuenta el modelo A
FIRMA = 'Elaborado por Claude Opus 5.5 medio'
H = 4  # semivida en años, igual que la predicción de la app


def prediccion():
    js = ("const N=require('./src/nucleo.js');const j=require('./data/enurm.json');"
          "const ps=(j.preguntas||[]).filter(q=>q&&q.enunciado&&q.anio);const c=N.conteos(ps);"
          "const ys=Object.keys(c).map(Number);"
          "const ids=j.asignaturas.map(a=>a.id).filter(id=>id!=='otras'&&ys.some(y=>c[y][id]));"
          "const p=N.predice(c,2027,{asigs:ids});"
          "console.log(JSON.stringify(Object.fromEntries(p.filas.map(f=>[f.id,{n:f.n,lo:f.lo,hi:f.hi,tend:f.tend}]))));")
    return json.loads(subprocess.run(['node', '-e', js], cwd=R, capture_output=True, text=True, check=True).stdout)


def tira_svg(cuenta):
    """una casilla por examen publicado; más oscuro = más preguntas."""
    pal = ['#E9E7E1', '#9FE1CB', '#5DCAA5', '#1D9E75', '#0F6E56']
    w, h, gap = 34, 22, 6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(ANIOS) * (w + gap)}" height="{h + 18}" '
           f'viewBox="0 0 {len(ANIOS) * (w + gap)} {h + 18}" role="img" font-family="system-ui,sans-serif">',
           f'<title>Preguntas por año, ENURM {ANIOS[0]} a {ANIOS[-1]}</title>']
    for i, y in enumerate(ANIOS):
        n = cuenta.get(y, 0)
        x = i * (w + gap)
        out.append(f'<rect x="{x}" y="0" width="{w}" height="{h}" rx="3" fill="{pal[min(n, 4)]}"><title>{y}: {n}</title></rect>')
        if n:
            out.append(f'<text x="{x + w / 2}" y="{h / 2 + 4}" font-size="11" text-anchor="middle" fill="{"#04342C" if n < 3 else "#FFFFFF"}">{n}</text>')
        if True:
            out.append(f'<text x="{x + w / 2}" y="{h + 14}" font-size="10" text-anchor="middle" fill="#5F5E5A">{y}</text>')
    out.append('</svg>')
    return '\n'.join(out)


def main():
    d = json.loads((R / 'data' / 'enurm.json').read_text(encoding='utf-8'))
    P = {q['id']: q for q in d['preguntas']}
    nombres = {a['id']: a['nombre'] for a in d['asignaturas']}
    pred = prediccion()
    global TOT
    ANIOS[:] = sorted({q['anio'] for q in d['preguntas']})
    TOT = {y: sum(1 for q in d['preguntas'] if q['anio'] == y and not q.get('anulada') and PRINC(q)) for y in ANIOS}
    mapa = {'firma': FIRMA, 'anios': ANIOS, 'asignaturas': []}
    indice = ['# Temario ENURM: Guía Temática oficial 2026 y exámenes publicados', '',
              f'_{FIRMA}._ Cada hecho cita las preguntas oficiales de las que sale. Los 302 temas tienen un desarrollo propio y, cuando las hay, novedades de guías clínicas recientes con su enlace; se avisa donde una guía actual contradice la respuesta que dio el ENURM.', '',
              '[Abrir el mapa interactivo](https://campusia-uasd.github.io/oraculoenurm/temario/)', '']
    fuentes = sorted((T / 'fuente').glob('*.json'))
    for f in sorted(fuentes, key=lambda p: -pred.get(p.stem, {}).get('n', 0)):
        a = f.stem
        src = json.loads(f.read_text(encoding='utf-8'))
        asg = src['asignacion']
        (T / a).mkdir(parents=True, exist_ok=True)
        # peso de cada tema dentro de la asignatura, con la semivida de la app
        peso = {t['id']: 0.0 for t in src['temas']}
        for qid, tid in asg.items():
            if P.get(qid) and not P[qid].get('anulada') and PRINC(P[qid]):
                peso[tid] += 0.5 ** ((ANIOS[-1] - P[qid]['anio']) / H)
        tot = sum(peso.values()) or 1
        pa = pred.get(a, {'n': 0, 'lo': 0, 'hi': 0, 'tend': 'estable'})
        fila = {'id': a, 'nombre': nombres.get(a, a), 'prevision': round(pa['n'], 1), 'intervalo': [pa['lo'], pa['hi']],
                'tendencia': pa['tend'], 'temas': []}
        indice += [f'## {nombres.get(a, a)} · {pa["n"]:.1f} preguntas previstas en 2027', '']
        for t in src['temas']:
            qs = [P[q] for q, tid in asg.items() if tid == t['id'] and q in P and not P[q].get('anulada')]
            cuenta = {}
            for q in qs:
                if PRINC(q): cuenta[q['anio']] = cuenta.get(q['anio'], 0) + 1
            # tendencia: media de los tres últimos exámenes frente a la de los anteriores
            rec = sum(cuenta.get(y, 0) for y in ANIOS[-3:]) / 3
            ant = sum(cuenta.get(y, 0) for y in ANIOS[:-3]) / max(1, len(ANIOS) - 3)
            tend = 'sube' if rec - ant >= 0.5 and rec >= 1.5 * ant else 'baja' if ant - rec >= 0.5 and rec <= ant / 1.5 else 'estable'
            prev = pa['n'] * peso[t['id']] / tot
            hechos = [{'texto': h['texto'], 'nota': h.get('nota', ''),
                       'preguntas': sorted(h['preguntas']), 'veces': len(h['preguntas'])} for h in t['hechos']]
            fila['temas'].append({'id': t['id'], 'nombre': t['nombre'], 'resumen': t['resumen'], 'preguntas': len(qs),
                                  'anios_con_pregunta': len(cuenta), 'prevision': round(prev, 2), 'tendencia': tend,
                                  'por_anio': [cuenta.get(y, 0) for y in ANIOS], 'hechos': hechos,
                                  'diagrama': t.get('diagrama', ''), 'ids': sorted(q['id'] for q in qs),
                                  'guia': t.get('guia', []), 'lectura': t.get('lectura', []), 'desarrollo': t.get('desarrollo', []), 'novedades': t.get('novedades', []), 'tarjetas': t.get('tarjetas', [])})
            (T / a / f'{t["id"]}.svg').write_text(tira_svg(cuenta), encoding='utf-8')
            md = [f'# {t["nombre"]}', '',
                  f'**{nombres.get(a, a)}** · {len(qs)} preguntas en {len(cuenta)} de {len(ANIOS)} exámenes publicados · '
                  f'previsión 2027: {prev:.1f} preguntas · tendencia: {tend}', '',
                  f'![Preguntas por año, {ANIOS[0]} a {ANIOS[-1]}]({t["id"]}.svg)', '', t['resumen'], '']
            if t.get('guia'):
                md += ['## Lo que pide la Guía Temática 2026', ''] + [f'- {x}' for x in t['guia']] + ([''] + [f'_Lectura: {" · ".join(t["lectura"])}_'] if t.get('lectura') else []) + ['']
            md += ['## Lo que pregunta el ENURM', ''] + ([] if hechos else ['_No salió en los ENURM publicados. Está en la Guía Temática oficial, así que puede salir._'])
            for h in hechos:
                cita = ', '.join(f'{q[:4]}·{int(q[5:])}' for q in h['preguntas'])
                md.append(f'- {h["texto"]} <sub>({h["veces"]}×: {cita})</sub>')
                if h['nota']: md.append(f'  - _Nota: {h["nota"]}_')
            if t.get('diagrama'):
                md += ['', '## Esquema', '', '```mermaid', t['diagrama'], '```']
            if t.get('desarrollo'):
                md += ['', '## Desarrollo']
                for sec in t['desarrollo']:
                    md += ['', f'### {sec["titulo"]}', ''] + [f'- {x}' for x in sec['puntos']]
            if t.get('novedades'):
                md += ['', '## Novedades que aún no han caído', '']
                md += [f'- {n["texto"]} <sub>([{n["fuente"]}]({n["url"]}))</sub>' for n in t['novedades']]
            if t.get('tarjetas'):
                md += ['', '## Tarjetas de repaso', '']
                for x in t['tarjetas']:
                    md += [f'<details><summary>{x["p"]}</summary>{x["r"]}</details>', '']
            md += ['', '---', f'_{FIRMA}. Temas y contenidos de la Guía Temática oficial 2026 (FCS-UASD). Hechos extraídos de las respuestas publicadas del ENURM; cita = año·número de pregunta. Las novedades citan su guía._', '']
            (T / a / f'{t["id"]}.md').write_text('\n'.join(md), encoding='utf-8')
            indice.append(f'- [{t["nombre"]}]({a}/{t["id"]}.md) · {len(qs)} preguntas · {prev:.1f} previstas')
        indice.append('')
        mapa['asignaturas'].append(fila)
    mapa['total_temas'] = sum(len(x['temas']) for x in mapa['asignaturas'])
    (T / 'temas.json').write_text(json.dumps(mapa, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # versión ligera para la app: tema y hecho de cada pregunta, y tarjetas de repaso
    app = {'firma': FIRMA, 'temas': [], 'hechos': [], 'preg': {}, 'tarjetas': []}
    for a in mapa['asignaturas']:
        for t in a['temas']:
            ti = len(app['temas'])
            app['temas'].append([t['id'], t['nombre'], a['id'], t['prevision']])
            for q in t['ids']: app['preg'][q] = [ti, -1]
            for h in t['hechos']:
                hi = len(app['hechos'])
                app['hechos'].append(h['texto'])
                for q in h['preguntas']:
                    if app['preg'].get(q, [None, 0])[0] == ti and app['preg'][q][1] < 0: app['preg'][q][1] = hi
            for k, x in enumerate(t['tarjetas']): app['tarjetas'].append([f"{t['id']}#{k}", ti, x['p'], x['r']])
    (T / 'app.json').write_text(json.dumps(app, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (T / 'README.md').write_text('\n'.join(indice), encoding='utf-8')
    print(f"{len(mapa['asignaturas'])} asignaturas, {mapa['total_temas']} temas")


if __name__ == '__main__':
    main()
