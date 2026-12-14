#!/usr/bin/env python3
"""OráculoENURM · fuentes del temario: temario/fuente/<asignatura>.json.

Une tres cosas:
  · temario/guia/guia_temas.json: los temas y contenidos de la Guía Temática oficial 2026 de la FCS-UASD
    (extraídos de temario/guia/guia_tematica_2026.txt, el texto del PDF https://fcsuasd.net/PDF/items/GUIA-TEMATICA-2026.pdf);
  · temario/fuente/asignacion.txt: el tema de cada pregunta publicada y el hecho que fija su respuesta (con nota si es discutible);
  · data/enurm.json: las preguntas, para las tarjetas de repaso (pregunta → respuesta publicada).
Después:  python3 scripts/temario_build.py

    python3 scripts/temario_fuente.py
"""
import json, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
F = R / 'temario' / 'fuente'


def main():
    temas = json.loads((R / 'temario' / 'guia' / 'guia_temas.json').read_text(encoding='utf-8'))
    P = {q['id']: q for q in json.loads((R / 'data' / 'enurm.json').read_text(encoding='utf-8'))['preguntas']}
    ANIOS = sorted({q.get('anio') or int(str(q['id'])[:4]) for q in P.values()})
    asig, hechos = {}, collections.defaultdict(list)
    for l in (F / 'asignacion.txt').read_text(encoding='utf-8').splitlines():
        if not l.strip() or l.startswith('#'): continue
        qid, tid, texto, *nota = l.split('|')
        asig[qid] = tid; hechos[tid].append({'texto': texto.strip(), 'preguntas': [qid], 'nota': (nota[0].strip() if nota else '')})
    por = collections.defaultdict(list)
    for t in temas: por[t['asig']].append(t)
    for a, ts in por.items():
        prev = {}   # lo escrito a mano (desarrollo, novedades, esquema, resumen propio) se conserva
        if (F / f'{a}.json').exists():
            prev = {t['id']: t for t in json.loads((F / f'{a}.json').read_text(encoding='utf-8'))['temas']}
        salida = {'asig': a, 'temas': [], 'asignacion': {q: t for q, t in sorted(asig.items()) if any(x['id'] == t for x in ts)}}
        for t in ts:
            qs = sorted(q for q, x in asig.items() if x == t['id'])
            n = len(qs)
            resumen = (f"Tema de la Guía Temática oficial 2026. En los ENURM publicados salió {n} {'vez' if n == 1 else 'veces'}."
                       if n else f'Tema de la Guía Temática oficial 2026. No salió en los ENURM publicados ({ANIOS[0]}-{ANIOS[-1]}).')
            tarj = [{'p': P[q]['enunciado'], 'r': P[q]['opciones'][P[q]['correcta'] - 1]} for q in qs if P.get(q) and P[q].get('correcta')]
            salida['temas'].append({'id': t['id'], 'nombre': t['nombre'], 'resumen': resumen, 'guia': t.get('puntos', []), 'lectura': t.get('lectura', []),
                                    'hechos': hechos.get(t['id'], []), 'diagrama': '', 'desarrollo': [], 'novedades': [], 'tarjetas': tarj})
            v = prev.get(t['id'], {})
            for k in ('diagrama', 'desarrollo', 'novedades'):
                if v.get(k): salida['temas'][-1][k] = v[k]
            if v.get('resumen_propio'): salida['temas'][-1]['resumen'] = v['resumen_propio']; salida['temas'][-1]['resumen_propio'] = v['resumen_propio']
        (F / f'{a}.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(por)} asignaturas, {len(temas)} temas, {len(asig)} preguntas asignadas')


if __name__ == '__main__':
    main()
