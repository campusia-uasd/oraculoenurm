#!/usr/bin/env python3
"""Pruebas del paso PDF → preguntas del ENURM.
    python3 tests/test_datos.py
1. Funciones puras con textos ficticios (reparación de enunciados partidos, bibliografía).
2. Si existe data/enurm.json, comprueba el banco: 100 preguntas por año (por modelo), 20 por área en su bloque, respuesta en todas,
   cotejos sin discrepancias, clasificación y temario coherentes con las asignaturas, y notas válidas."""
import sys, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'scripts'))
import enurm_datos as E

ok = True
def check(nombre, cond, extra=''):
    global ok; ok &= bool(cond); print(('✓' if cond else '✕'), nombre, extra)

a = {'enunciado': 'Es cualquier acumulación de líquido pleural:', 'ref': 'Schwartz. 10ma Ed. Capitulo 19. Pag. 680 Se obtiene un recién nacido con hipocalcemia como una'}
b = {'enunciado': 'alteración metabólica. ¿Cuál es el valor?', 'ref': ''}
E.repara([a, b])
check('el inicio del caso pegado a la cita vuelve a su pregunta', b['enunciado'].startswith('Se obtiene') and a['ref'].endswith('680'), b['enunciado'][:40])
c = {'enunciado': 'Otra.', 'ref': ''}; dd = {'enunciado': 'descargada en pdf virtual Access medicine (puntos claves) ¿Glucoproteína gástrica?', 'ref': ''}
E.repara([c, dd]); check('un trozo de bibliografía delante del enunciado se quita', dd['enunciado'].startswith('¿Glucoproteína'), dd['enunciado'][:40])
check('«medición» no se toma por «edición»', not E.REFISH.search('la medición del calcio'))
check('la bibliografía se reconoce', bool(E.REF.search('Guyton y Hall. Tratado de Fisiología Medica. 13va edición. Cap. 25. Pág. 305')))
check('normalización sin tildes ni signos', E.norm('¿Cuál es el K+ ?') == 'cual es el k+')

J = R / 'data' / 'enurm.json'
if J.exists():
    d = json.loads(J.read_text(encoding='utf-8')); ps = d['preguntas']
    asig = {a['id']: a for a in json.loads((R / 'data' / 'asignaturas.json').read_text(encoding='utf-8'))['asignaturas']}
    anios = sorted({q['anio'] for q in ps})
    for y in anios:
        qy = [q for q in ps if q['anio'] == y]
        mods = sorted({q.get('modelo') or '' for q in qy})
        for m in mods:
            ns = [q['n'] for q in qy if (q.get('modelo') or '') == m]
            if m in ('', 'A'): check(f'{y}{" modelo " + m if m else ""}: 100 preguntas numeradas 1-100', sorted(ns) == list(range(1, 101)))
            else: check(f'{y} modelo {m}: números sin repetir entre 1 y 100', len(ns) == len(set(ns)) and all(1 <= n <= 100 for n in ns), str(len(ns)))
        check(f'{y}: todas con 4 opciones no vacías', all(len(q['opciones']) == 4 and all(q['opciones']) for q in qy))
        sin = [q['id'] for q in qy if q['correcta'] not in (1, 2, 3, 4)]
        check(f'{y}: respuesta en todas (como mucho 2 ilegibles)', len(sin) <= 2, str(sin))
        for k, a in enumerate(E.AREAS_POS):
            check(f'{y}: preguntas {20 * k + 1}-{20 * k + 20} en el área {a}', all(q['area'] == a for q in qy if 20 * k < q['n'] <= 20 * k + 20))
    check('cada asignatura está en el área de su bloque', all(asig[q['asig']]['area'] == q['area'] for q in ps), str([q['id'] for q in ps if asig.get(q['asig'], {}).get('area') != q['area']][:5]))
    for e in d['examenes']:
        cr = e.get('cotejo_referencias'); cp = e.get('cotejo_patron'); cv = e.get('cotejo_versiones') or {}
        if cp: check(f"{e['anio']}: plantilla oficial = respuesta resaltada", cp['coinciden'] == cp['de'], str(cp))
        if cr: check(f"{e['anio']}: versión con referencias sin discrepancias", not cr['discrepan'], str(cr['discrepan']))
        check(f"{e['anio']}: las demás versiones dan la misma respuesta (≤1 diferencia por versión, errores de texto)", all(x.get('distinta', 0) <= 1 for x in cv.values()), str(cv))
    ids = {q['id'] for q in ps}
    asg = [l.split('|')[:2] for l in (R / 'temario' / 'fuente' / 'asignacion.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]
    check('temario: cada pregunta tiene un tema', {a for a, _ in asg} == ids, str(len(asg)))
    temas = {t['id']: t['asig'] for t in json.loads((R / 'temario' / 'guia' / 'guia_temas.json').read_text(encoding='utf-8'))}
    P = {q['id']: q for q in ps}
    check('temario: el tema es de la misma asignatura que la pregunta', all(temas.get(t) == P[q]['asig'] for q, t in asg), str([(q, t) for q, t in asg if temas.get(t) != P[q]['asig']][:5]))
    notas = json.loads((R / 'data' / 'notas.json').read_text(encoding='utf-8')).get('notas') or {}
    check('notas: cada id existe', all(k in ids for k in notas))

print('\nTODO OK' if ok else '\nHAY FALLOS'); sys.exit(0 if ok else 1)
