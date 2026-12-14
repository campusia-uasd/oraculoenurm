#!/usr/bin/env python3
"""OráculoENURM · de los PDF publicados por la FCS-UASD a data/enurm.json (sin red).

    python3 scripts/enurm_datos.py

Para cada año (carpeta data/raw/<año>/):
  1. Toma la versión A del examen (las versiones B-E tienen las mismas preguntas en otro orden).
  2. Separa preguntas, opciones a-d y la bibliografía que cita cada pregunta.
  3. Respuesta correcta: la opción resaltada en amarillo en el PDF (así la publica la Facultad).
     Si hay plantilla de respuestas (patrones.json, de las hojas «PATRON» leídas con scripts/enurm_patrones.py), se coteja.
     Si hay versión «referencias» (respuesta en negrita y bibliografía), se usa para la bibliografía y para cotejar.
  4. Coteja la respuesta de cada pregunta en las demás versiones (misma pregunta → misma opción correcta).
  5. Clasifica cada pregunta (data/clasificacion_ia.json si existe; si no, palabras clave de data/asignaturas.json).
  6. Escribe data/enurm.json (lo que lee la app) y data/informe.md.
Nada se inventa: sin opción marcada, correcta = null y la pregunta no entra en simulacros."""
import json, re, sys, datetime, pathlib, unicodedata
from difflib import SequenceMatcher

R = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = R / 'data' / 'raw', R / 'data'

NUMQ = re.compile(r'^\s*(\d{1,3})\s*[.)-]\s*(.*)$')
OPT = re.compile(r'^\s*([a-dA-D])\s*[.)]\s*(.*)$')
LIBROS = r'Nelson|Guyton|Harrison|Goldman|Cecil|Williams|Moore|Langman|Sadler|Robbins|Kumar|Ross|Goodman|Rouvi|Sabiston|Schwartz|Berek|Novak|Botero|Jawetz|Rojas|Spicer|Laguna|Harper|Karp|Jorde|Thompson|Argente|Bates|Mart[ií]nez Navarro|Kliegman|DSM|Latarjet|Netter|Tortora|Lehninger|Murray|Katzung|Piura|Gartner|Snell|Testut|Mandell|Farreras|Hurst|Braunwald'
REF = re.compile(r'(\bedici[oó]n|\bed\b\.?|\bcap[ií]tulo|\bcap\.|\bp[aá]gs?\b\.?|tratado de|elsevier|mcgraw|panamericana|editorial|wolters|' + LIBROS + r')', re.I)
REF_INI = re.compile(r'^(' + LIBROS + r')\b', re.I)


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '').lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ+]+', ' ', s).strip()


AREAS_POS = ['basicas', 'pedia', 'gineobs', 'mi', 'cirugia']   # el ENURM pone 20 preguntas de cada área, en este orden (2024 y 2025)
AMARILLO = lambda c: isinstance(c, (tuple, list)) and len(c) == 3 and c[0] > 0.8 and c[1] > 0.8 and c[2] < 0.4


def lineas(pdf):
    """[(texto, resaltada_en_amarillo, negrita)] en orden de lectura"""
    import pdfplumber
    out = []
    with pdfplumber.open(pdf) as p:
        for pg in p.pages:
            rs = [r for r in pg.rects if AMARILLO(r.get('non_stroking_color'))]
            ws = pg.extract_words(use_text_flow=True, extra_attrs=['fontname'])
            filas = []
            for w in ws:
                if filas and abs(w['top'] - filas[-1]['top']) < 3: filas[-1]['w'].append(w)
                else: filas.append({'top': w['top'], 'w': [w]})
            for f in filas:
                ws_ = sorted(f['w'], key=lambda w: w['x0']); txt = ' '.join(w['text'] for w in ws_)
                if not txt.strip(): continue
                bot = max(w['bottom'] for w in ws_)
                hl = any(r['top'] - 4 <= f['top'] and r['bottom'] + 4 >= bot and any(r['x0'] - 2 <= w['x0'] <= r['x1'] for w in ws_) for r in rs)
                neg = sum(len(w['text']) for w in ws_ if 'Bold' in w['fontname']) / max(1, sum(len(w['text']) for w in ws_))
                out.append((txt, hl, neg))
    return out


# ── lector de exámenes por posición de las palabras (opciones en una o dos columnas, marcas en amarillo, rojo o negrita) ──
AMAR = lambda c: isinstance(c, (tuple, list)) and len(c) == 3 and c[0] > 0.8 and c[1] > 0.8 and c[2] < 0.4
MK = re.compile(r'^([a-eA-E])\s*[).](.*)$')
NUM = re.compile(r'^(\d{1,3})\s*(?:[.,]-?|\)|-)$|^(\d{1,3})[.,]-?(\S.*)$')
LIBROS2 = r'Nelson|Guyton|Gayton|Harrison|Goldman|Cecil|Williams|Moore|Langman|Sadler|Robbins|Kumar|Ross|Goodman|Rouvi|Sabiston|Schwartz|Berek|Novak|Botero|Jawetz|Rojas|Spicer|Laguna|Harper|Karp|Jorde|Thompson|Argente|Bates|Mart[ií]nez Navarro|Kliegman|DSM|Latarjet|Netter|Tortora|Snell|Mandell|Farreras|Braunwald|MOPECE|M[oó]dulo de|Manual de|Gu[ií]a|Norma|Fundamentos|Tratado|Carey|Jordi|Inmunolog[ií]a de|Obstetricia de|Schwarcz|Rhoades|Epidemiolog[ií]a cl[ií]nica'
REF = re.compile(r'(\bedici[oó]n|\bed\b\.?|\bcap[ií]tulo|\bcap\.|\bp[aá]gs?\b\.?|p[aá]gina|tratado de|elsevier|mcgraw|panamericana|editorial|editora|wolters|masson|\bEn:|Kasper|Fauci|Loscalzo|et al\b|\(\d{4}\)|\b(?:' + LIBROS2 + r')\b)', re.I)
AUTOR = re.compile(r'^[A-ZÁÉÍÓÚ][a-záéíóúñ]+(?: [A-Za-záéíóúñ]+){0,2},? (?:[A-Z]\.|Jr\b|[A-Z][a-záéíóú]+ [A-Z]\.|[A-Z] ?[A-Z]?\b,)')

def filas(pdf):
    import pdfplumber
    """[{t, x0, words:[{text,x0,top,bold,hl}]}] en orden; cada palabra sabe si está en negrita o resaltada"""
    out = []
    with pdfplumber.open(pdf) as p:
        for pi, pg in enumerate(p.pages):
            rs = [r for r in pg.rects if AMAR(r.get('non_stroking_color'))]
            ws = pg.extract_words(extra_attrs=['fontname', 'non_stroking_color'], keep_blank_chars=False, x_tolerance=1.5)
            for w in ws:
                cx = (w['x0'] + w['x1']) / 2; cy = (w['top'] + w['bottom']) / 2
                w['hl'] = any(r['x0'] - 1 <= cx <= r['x1'] + 1 and r['top'] - 2 <= cy <= r['bottom'] + 2 for r in rs)
                w['bold'] = 'Bold' in w['fontname'] or 'Black' in w['fontname']
                c = w.get('non_stroking_color'); w['rojo'] = isinstance(c, (tuple, list)) and len(c) == 3 and c[0] > 0.6 and c[1] < 0.35 and c[2] < 0.35
                w['top'] += pi * 10000
            ws.sort(key=lambda w: (round(w['top'] / 4), w['x0']))
            fl = []
            for w in ws:
                if fl and abs(w['top'] - fl[-1]['top']) < 4.5: fl[-1]['w'].append(w)
                else: fl.append({'top': w['top'], 'w': [w]})
            for f in fl:
                f['w'].sort(key=lambda w: w['x0']); f['x0'] = f['w'][0]['x0']; f['t'] = ' '.join(w['text'] for w in f['w'])
                if re.fullmatch(r'\d{1,3}|[A-E]|\d{1,3} [A-E]|[A-E] \d{1,3}|P[aá]gina \d+( de \d+)?', f['t'].strip()): continue   # pie de página: número y versión
                out.append(f)
    return out

def junta_marcas(ws):
    """«c» «)» → «c)»; devuelve lista de palabras"""
    o = []
    for w in ws:
        if o and w['text'] in (')', '.') and re.fullmatch(r'[a-eA-E]', o[-1]['text']): o[-1] = dict(o[-1], text=o[-1]['text'] + w['text']); continue
        if o and re.fullmatch(r'[.,]-?', w['text']) and re.fullmatch(r'\d{1,3}', o[-1]['text']) and len(o) == 1: o[-1] = dict(o[-1], text=o[-1]['text'] + w['text']); continue
        o.append(w)
    return o

def es_marca(w):
    m = MK.match(w['text'])
    return m if m and (len(w['text']) <= 2 or w['text'][1] in ').' ) and w['text'][0].islower() else None

def parse_examen(pdf, nmax=100):
    F = filas(pdf); qs = []; esperado = 1; i = 0; prefijo = []
    def nueva_pregunta(f):
        ws = junta_marcas(f['w']); t0 = ws[0]['text']
        m = NUM.match(t0)
        if not m: return None
        n = int(m.group(1) or m.group(2))
        if n != esperado: return None
        resto = ([m.group(3)] if m.group(3) else []) + [w['text'] for w in ws[1:]]
        return ' '.join(resto)
    cur = None; estado = None; opts = {}; margen = None
    for f in F:
        ws = junta_marcas(f['w'])
        st = nueva_pregunta(f) if (estado in (None, 'post', 'pre') or (estado == 'op' and len(opts) == 4)) else None
        if st is not None:
            if cur: qs.append(cerrar(cur, opts))
            cur = {'n': esperado, 'enun': ' '.join(prefijo + [st]).strip(), 'ref': []}; prefijo = []; opts = {}; estado = 'enun'; esperado += 1; margen = None
            if esperado > nmax + 1: break
            continue
        if cur is None: continue
        marcas = [(k, w) for k, w in enumerate(ws) if es_marca(w)]
        if estado in ('enun', 'op') and len(opts) < 4:
            falta = [L for L in 'abcd' if L not in opts]
            if not marcas and falta and re.fullmatch(r'[a-d]', ws[0]['text']) and ws[0]['text'] == falta[0] and estado == 'op':   # «d Covid-19»
                ws[0] = dict(ws[0], text=ws[0]['text'] + ')'); marcas = [(0, ws[0])]
        if estado in ('enun', 'op') and marcas and len(opts) < 4:
            # palabras antes de la primera marca: continuación de la opción izquierda (raro) o del enunciado
            for j, (k, w) in enumerate(marcas):
                L = MK.match(w['text']).group(1).lower()
                if L not in 'abcd' or L in opts:   # «e)» en lugar de «c)»: la primera letra que falta
                    falta = [x for x in 'abcd' if x not in opts]
                    if not falta: continue
                    L = falta[0] if L == 'e' or L in opts else L
                fin = marcas[j + 1][0] if j + 1 < len(marcas) else len(ws)
                resto = MK.match(w['text']).group(2)
                cuerpo = ([{'text': resto, 'bold': w['bold'], 'hl': w['hl'], 'rojo': w['rojo'], 'x0': w['x0'], 'top': w['top']}] if resto else []) + ws[k + 1:fin]
                if L not in opts: opts[L] = {'x': w['x0'], 'top': w['top'], 'w': list(cuerpo)}
            if margen is None: margen = min(o['x'] for o in opts.values())
            estado = 'op'; continue
        if estado == 'op':
            # ¿fin de las opciones? línea que empieza en el margen de las marcas (referencia o caso siguiente)
            if len(opts) == 4 and f['x0'] <= margen + 3:
                ult = max(opts, key=lambda L: max([w['top'] for w in opts[L]['w']] or [opts[L]['top']]))
                txt_ult = ' '.join(w['text'] for w in opts[ult]['w']).strip()
                sigue = not REF.search(f['t']) and not AUTOR.match(f['t']) and (f['t'][:1].islower() or (txt_ult and txt_ult[-1] not in '.:;?)' and not re.match(r'^(Paciente|Femenina|Masculino|Mujer|Hombre|Niñ|Lactante|Recién|Usted|Se |En |Un |Una |El |La |Los |Las )', f['t'])))
                if sigue:
                    opts[ult]['w'] += ws; continue
                estado = 'post'
            else:
                cols = sorted({round(o['x']) for o in opts.values()})
                for w in ws:
                    # a qué columna va: la marca con x <= palabra más cercana
                    cand = [(L, o) for L, o in opts.items() if o['x'] - 4 <= w['x0'] and o['top'] <= w['top'] + 3]
                    if not cand: continue
                    xs = max(o['x'] for _, o in cand)
                    cand = [(L, o) for L, o in cand if abs(o['x'] - xs) < 6]
                    L, o = max(cand, key=lambda c: c[1]['top'])
                    o['w'].append(w)
                continue
        if estado == 'enun':
            cur['enun'] += ' ' + f['t']; continue
        if estado == 'post':
            t = f['t']
            if REF.search(t) or (cur['ref'] and not prefijo and (len(t) < 30 or re.match(r'^(p[aá]g|p\.|cap|\d|[A-Z][a-z]+,? [A-Z]\.|Interamericana|Editora|Editorial)', t, re.I)) and not re.match(r'^(¿|Paciente|Femenina|Masculino|Mujer|Hombre|Niñ|Lactante|Recién)', t)):
                if not prefijo: cur['ref'].append(t); continue
            prefijo.append(t)
    if cur: qs.append(cerrar(cur, opts))
    return repara(qs)


REFISH = re.compile(r'(pdf|access ?medicine|puntos claves|descargad|cap[ií]tulo|cap\.|p[aá]g|\bedici[oó]n|\bed\.)', re.I)


def repara(qs):
    """enunciados que el PDF parte mal: un trozo de bibliografía delante, o el inicio del caso pegado a la cita anterior."""
    for a, b in zip(qs, qs[1:]):
        e = b['enunciado']
        if not e or not e[0].islower():
            continue
        m = re.match(r'(.{0,120}?[.)])\s+(?=[A-ZÁÉÍÓÚÑ¿])', e)
        if m and REFISH.search(m.group(1)):
            b['enunciado'] = e[m.end():]
            continue
        m = re.search(r'p[aá]g\.?\s*\d+(?:\s*(?:y|,|-|–)\s*\d+)*\s+(.{15,})$', a.get('ref') or '', re.I)
        if m and not REF.search(m.group(1)):
            b['enunciado'] = m.group(1).rstrip() + ' ' + e
            a['ref'] = a['ref'][:m.start(1)].rstrip()
    return qs

COLA = re.compile(r'^\(?(?:(?:' + LIBROS2 + r')\b|Brunicardi|Referencias?:|Fuente:|tabla\s?\d|p\.\s?\d|Espa[ñn]a\.|\d{1,3},\s*(tabla|p\.)|cap[ií]tulo|cap\.|p[aá]g|edici[oó]n|ed\.|reimpresi|ginecolog[ií]a\b|obstetricia,|\d{1,3} [A-E]$|\d{1,3}$)', re.I)
def cerrar(cur, opts):
    for L, o in opts.items():   # bibliografía o pie de página que la maquetación pone a la derecha de la opción
        ws = sorted(o['w'], key=lambda w: (round(w.get('top', 0) / 4), w['x0']))
        for k in range(1, len(ws)):
            if COLA.match(' '.join(w['text'] for w in ws[k:])) and (ws[k]['x0'] - ws[k - 1]['x0'] > 0 or ws[k].get('top', 0) != ws[k - 1].get('top', 0)):
                cur['ref'].append(' '.join(w['text'] for w in ws[k:] if not re.fullmatch(r'\d{1,3}|[A-E]', w['text']))); o['w'] = ws[:k]; break
    une = lambda x: re.sub(r'(\w)- (?=[a-záéíóúñü])', r'\1', re.sub(r'\s+', ' ', x)).strip()
    q = {'n': cur['n'], 'enunciado': une(cur['enun']), 'ref': une(' '.join(cur['ref']))}
    q['opciones'] = [une(' '.join(w['text'] for w in sorted(opts[L]['w'], key=lambda w: (round(w['top'] / 4), w['x0'])))) if L in opts else '' for L in 'abcd']
    hl = [L for L in 'abcd' if L in opts and opts[L]['w'] and sum(w['hl'] for w in opts[L]['w']) / len(opts[L]['w']) > 0.5]
    bo = [L for L in 'abcd' if L in opts and opts[L]['w'] and sum(w['bold'] for w in opts[L]['w']) / len(opts[L]['w']) > 0.6]
    ro = [L for L in 'abcd' if L in opts and opts[L]['w'] and sum(w.get('rojo', False) for w in opts[L]['w']) / len(opts[L]['w']) > 0.5]
    q['marca_rojo'] = 'abcd'.index(ro[0]) + 1 if len(ro) == 1 else None
    q['marca_hl'] = 'abcd'.index(hl[0]) + 1 if len(hl) == 1 else None
    q['marca_bold'] = 'abcd'.index(bo[0]) + 1 if len(bo) == 1 else None
    q['marcada'] = q['marca_hl'] or q['marca_rojo'] or q['marca_bold']
    q['enunciado'] = re.sub(r'^\d{1,3}\s*[.)]\s+', '', q['enunciado']); q['ref'] = re.sub(r'^(Referencia|Fuente)s?:\s*', '', q['ref'], flags=re.I)
    q['imagen'] = bool(re.search(r'\bfigura\b|\bimagen (adjunta|siguiente|que se muestra)|observe la imagen|ver imagen', q['enunciado'], re.I))
    return q



def parse_referencias(pdf):
    """Versión «referencias»: opciones sin letra, la correcta en negrita y la bibliografía al final de cada pregunta.
    Devuelve [{n, texto (enunciado+opciones), lineas:[(texto, negrita)], ref}]"""
    L = lineas(pdf); bl = []; esp = 1
    for t, _, neg in L:
        m = NUMQ.match(t)
        if m and int(m.group(1)) == esp: bl.append({'n': esp, 'l': [(m.group(2), neg)]}); esp += 1; continue
        if bl: bl[-1]['l'].append((t, neg))
    for b in bl:
        refs = [t for t, _ in b['l'] if REF.search(t) and (REF_INI.search(t) or re.search(r'cap|p[aá]g|edici', t, re.I))]
        b['ref'] = ' '.join(refs[-1:]) if refs else ''
        b['texto'] = norm(' '.join(t for t, _ in b['l']))
    return bl


def empareja(q, bloques):
    st = norm(q['enunciado'])[:140]
    mejor, s = None, 0
    for b in bloques:
        r = SequenceMatcher(None, st, b['texto'][:len(st)]).ratio()
        if r > s: mejor, s = b, r
    return mejor if s > 0.75 else None


def negrita_en(q, b):
    """opción de q que aparece en negrita en el bloque de referencias (None si no es única)"""
    lins = b['l'][1:]; cand = set()
    for i, o in enumerate(q['opciones']):
        no = norm(o)
        for t, neg in lins:
            nt = norm(t)
            if neg > 0.6 and nt and (nt == no or (len(nt) > 6 and no.startswith(nt)) or (len(no) > 6 and nt.startswith(no))): cand.add(i + 1)
    return cand.pop() if len(cand) == 1 else None


def version_de(p):
    """letra de la versión en el nombre del fichero («Exam-B-2025», «Enurm24_C», «ENURM-2021-A», «D26»); si no hay, «A»"""
    m = re.search(r'(?:^|[\s_\-.,])([A-E])(?=[\s_\-.,]|$)', p.stem) or re.search(r'^([A-E])\d{2}$', p.stem)
    return m.group(1).upper() if m else 'A'


def clave(q): return norm(q['enunciado'])[-90:] + '|' + '|'.join(sorted(norm(o)[:25] for o in q['opciones']))


def mismo(a, b):
    """¿misma pregunta en dos versiones? mismo final del enunciado o mismas opciones"""
    if norm(a['enunciado'])[-70:] == norm(b['enunciado'])[-70:]: return True
    oa, ob = {norm(o)[:25] for o in a['opciones']}, {norm(o)[:25] for o in b['opciones']}
    return len(oa & ob) >= 3 and SequenceMatcher(None, norm(a['enunciado'])[-120:], norm(b['enunciado'])[-120:]).ratio() > 0.8


def texto_resp(q): return norm(q['opciones'][q['marcada'] - 1]) if q.get('marcada') else None


def procesa_anio(anio, d):
    """Un año: una o varias versiones. Si una versión repite las preguntas de otra en otro orden, solo sirve para cotejar;
    si trae preguntas distintas (2021, 2022), sus preguntas se añaden como otro «modelo»."""
    fu = json.loads((d / 'origen.json').read_text(encoding='utf-8')) if (d / 'origen.json').exists() else {}
    inf = {'anio': anio, 'ok': False, 'fuente': fu.get('fuente', 'fcsuasd')}
    pdfs = sorted(d.glob('*.pdf'))
    refs_pdf = [p for p in pdfs if re.search(r'referenc', p.name, re.I)]
    vers = {}
    for p in pdfs:
        if p in refs_pdf: continue
        vers.setdefault(version_de(p), p)
    if not vers: inf['error'] = 'sin examen'; return [], inf
    parsed = {v: parse_examen(p) for v, p in sorted(vers.items())}
    modelos, cotejo = [], {}
    for v, qs in parsed.items():
        if len(qs) < 90: inf.setdefault('avisos', []).append(f'versión {v}: solo {len(qs)} preguntas'); continue
        base = next((m for m in modelos if sum(1 for q in qs if any(mismo(q, b) for b in parsed[m])) >= 90), None)
        if base is None: modelos.append(v); continue
        # versión permutada de «base»: coteja la respuesta y rellena huecos
        ok = dif = 0
        for q in parsed[base]:
            o = next((x for x in qs if mismo(q, x)), None)
            if not o or not o.get('marcada'): continue
            if not q.get('marcada'):
                k = next((i for i, op in enumerate(q['opciones']) if norm(op) == texto_resp(o)), None)
                if k is not None: q['marcada'] = k + 1; q['origen_resp'] = f'versión {v}'
                continue
            a, b = texto_resp(q), texto_resp(o)
            if a == b or a.startswith(b) or b.startswith(a): ok += 1
            else: dif += 1
        cotejo[v] = {'emparejadas': ok + dif, 'misma_respuesta': ok, 'distinta': dif, 'de': base}
    inf['cotejo_versiones'] = cotejo; inf['modelos'] = modelos
    pat = json.loads((d / 'patrones.json').read_text(encoding='utf-8')) if (d / 'patrones.json').exists() else {}
    for v in modelos:
        if pat.get(v):
            qs = parsed[v]
            inf.setdefault('cotejo_patron', {'coinciden': 0, 'de': 0, 'fuente': pat.get('fuente', '')})
            inf['cotejo_patron']['coinciden'] += sum(1 for q in qs if q['marcada'] == pat[v].get(str(q['n'])))
            inf['cotejo_patron']['de'] += sum(1 for q in qs if str(q['n']) in pat[v])
            for q in qs:
                if q['marcada'] is None and pat[v].get(str(q['n'])): q['marcada'] = pat[v][str(q['n'])]; q['origen_resp'] = 'plantilla'
    if refs_pdf:
        bl = parse_referencias(refs_pdf[0]); c = {'coinciden': 0, 'discrepan': [], 'sin_negrita': 0}
        for q in parsed[modelos[0]]:
            b = empareja(q, bl)
            if not b: continue
            if not q['ref'] and b['ref']: q['ref'] = b['ref']
            k = negrita_en(q, b)
            if k is None: c['sin_negrita'] += 1
            elif k == q['marcada']: c['coinciden'] += 1
            else: c['discrepan'].append(q['n'])
        inf['cotejo_referencias'] = c
    out, vistos, idx = [], [], 0
    for mi, v in enumerate(modelos):
        previos = list(vistos)
        for q in parsed[v]:
            idx += 1
            if any(mismo(q, x) for x in previos): continue   # la misma pregunta en dos modelos (2022 D repite casi todo A-C): una sola vez
            vistos.append(q)
            out.append({'id': f"{anio}-{idx:03d}", 'anio': anio, 'n': q['n'], **({'modelo': v} if len(modelos) > 1 else {}),
                        'area': AREAS_POS[(q['n'] - 1) // 20] if q['n'] <= 100 else 'otras', 'enunciado': q['enunciado'], 'opciones': q['opciones'],
                        'correcta': q.get('marcada'), 'anulada': False, 'imagen': q['imagen'], 'fuente': inf['fuente'], **({'ref': q['ref']} if q['ref'] else {})})
    inf.update(preguntas=len(out), opciones=4, version=modelos[0], ficheros=[str(p.relative_to(R)) for p in vers.values()])
    inf['con_respuesta'] = sum(1 for q in out if q['correcta']); inf['con_ref'] = sum(1 for q in out if q.get('ref')); inf['anuladas'] = 0; inf['huecos'] = []
    inf['marca'] = fu.get('marca', '')
    inf['ok'] = True
    return out, inf


def clasifica(q, asigs):
    en, op = ' ' + norm(q['enunciado']) + ' ', ' ' + norm(' '.join(q['opciones'])) + ' '
    pts = {}
    for a in asigs:
        s = 0
        for kw in a['kw']:
            k = norm(kw); w = len(k.split()); rx = re.compile(r'(?<![a-z0-9])' + re.escape(k))
            s += 2 * w * len(rx.findall(en)) + w * len(rx.findall(op))
        if s: pts[a['id']] = s * a.get('peso', 1)
    if not pts: return 'otras', 0.0
    o = sorted(pts.items(), key=lambda x: -x[1]); return o[0][0], round(o[0][1] / sum(pts.values()), 2)


def main():
    cfg = json.loads((OUT / 'asignaturas.json').read_text(encoding='utf-8')); asigs = cfg['asignaturas']
    preg, informes = [], []
    for d in sorted(p for p in RAW.glob('20[0-9][0-9]') if p.is_dir()):
        try: qs, inf = procesa_anio(int(d.name), d)
        except Exception as e: qs, inf = [], {'anio': int(d.name), 'ok': False, 'error': f'{type(e).__name__}: {e}'}
        preg += qs; informes.append(inf)
    ia = json.loads((OUT / 'clasificacion_ia.json').read_text(encoding='utf-8')) if (OUT / 'clasificacion_ia.json').exists() else {}
    ia = ia.get('asig', ia)
    for q in preg:
        if q['id'] in ia: q['asig'], q['conf'], q['metodo'] = ia[q['id']], 1.0, 'ia'
        else: q['asig'], q['conf'] = clasifica(q, [a for a in asigs if a['area'] == q.get('area')] or asigs); q['metodo'] = 'palabras'
    datos = {'generado': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
             'fuente': 'Exámenes ENURM publicados por la Facultad de Ciencias de la Salud de la UASD (fcsuasd.net), con la respuesta resaltada',
             'clasificacion': 'IA (data/clasificacion_ia.json) cuando existe; si no, palabras clave (data/asignaturas.json)',
             'areas': cfg['areas'],
             'asignaturas': [{'id': x['id'], 'nombre': x['nombre'], 'area': x['area']} for x in asigs] + [{'id': 'otras', 'nombre': 'Sin clasificar', 'area': 'otras'}],
             'examenes': informes, 'preguntas': preg}
    (OUT / 'enurm.json').write_text(json.dumps(datos, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    L = ['# Informe de extracción · OráculoENURM', '', f"Generado: {datos['generado']}", '',
         '| Año | Preguntas | Con respuesta | Con bibliografía | Cotejo plantilla | Cotejo referencias | Cotejo versiones | Estado |', '|---|---|---|---|---|---|---|---|']
    for i in informes:
        cp = i.get('cotejo_patron'); cr = i.get('cotejo_referencias'); cv = i.get('cotejo_versiones') or {}
        t_cp = f"{cp['coinciden']}/{cp['de']}" if cp else '—'
        t_cr = f"{cr['coinciden']} iguales, {len(cr['discrepan'])} distintas {cr['discrepan']}, {cr['sin_negrita']} sin negrita" if cr else '—'
        t_cv = '; '.join(f"{v}: {x.get('misma_respuesta', 0)}/{x.get('emparejadas', 0)}" for v, x in cv.items()) or '—'
        estado = '✓' if i['ok'] else '✕ ' + i.get('error', '')
        L.append(f"| {i['anio']} | {i.get('preguntas', 0)} | {i.get('con_respuesta', 0)} | {i.get('con_ref', 0)} | {t_cp} | {t_cr} | {t_cv} | {estado} |")
    sc = sum(1 for q in preg if q['asig'] == 'otras'); nia = sum(1 for q in preg if q.get('metodo') == 'ia')
    L += ['', f'Preguntas totales: {len(preg)} · clasificadas con IA: {nia} · sin clasificar: {sc}', '',
          'Cotejo de versiones: preguntas de la versión A encontradas en esa versión / con la misma respuesta.',
          'Revisa a mano al menos 20 preguntas por año contra el PDF antes de fiarte de los datos.']
    (OUT / 'informe.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('\n'.join(L))
    return 0 if preg else 1


if __name__ == '__main__':
    sys.exit(main())
