#!/usr/bin/env python3
"""OráculoENURM · descarga los ENURM que publica la Facultad de Ciencias de la Salud de la UASD (fcsuasd.net).

    python3 scripts/enurm_fetch.py            # descubre y descarga en data/raw/<año>/
    python3 scripts/enurm_fetch.py --listar   # solo muestra lo que encontraría

1. Lee las páginas de la oficina de residencias (examen.php y la portada) y recoge los enlaces a PDF cuyo nombre
   dice «enurm» (se descartan instructivos, guías y Odontología).
2. Añade las URL de data/fuentes.json (las que ya se conocen y las que se escriban a mano, también de terceros).
3. Del nombre saca el año («Enurm24», «ENURM 2018») y la versión (A, B, C…). Un nombre con «referencias»,
   «respuestas» o «soporte» es la versión con la respuesta marcada y la bibliografía.
4. Guarda cada PDF en data/raw/<año>/<nombre>.pdf y anota en data/fuentes.json su URL, tamaño y sha256.
El año definitivo lo comprueba enurm_datos.py en el propio texto del examen."""
import argparse, hashlib, json, pathlib, re, sys, urllib.parse, urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
RAW, FUENTES = R / 'data' / 'raw', R / 'data' / 'fuentes.json'
BASE = 'https://fcsuasd.net/'
PAGINAS = [BASE + 'examen.php', BASE]
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36', 'Accept': 'text/html,application/pdf,*/*'}
DESCARTA = re.compile(r'instructivo|gu[ií]a|odo|maxilo|ubicaci|mapa|calificaci|reclamo|requisito', re.I)
QUIERE = re.compile(r'enurm|^exam[-_ ]', re.I)


def get(url, timeout=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def anio_de(nombre):
    """«Enurm24 A» → 2024 · «ENURM 2018 con respuestas» → 2018 · «ENURM-2021» → 2021. None si no hay año."""
    m = re.search(r'enurm[\s_\-]*?(20\d\d)\b', nombre, re.I) or re.search(r'exam[\s_\-]*[a-e][\s_\-]*(20\d\d)', nombre, re.I) or re.search(r'enurm[\s_\-]*?(\d\d)(?!\d)', nombre, re.I) or re.search(r'\b(20[012]\d)\b', nombre)
    if not m: return None
    y = int(m.group(1)); return y + 2000 if y < 100 else y


def tipo_de(nombre):
    n = nombre.lower()
    if re.search(r'referenc|respuest|soporte|resp\b|bibliog', n): return 'con_respuestas'
    m = re.search(r'(?:enurm[^a-z]*\d{2,4}|exam(?:en)?)[\s_\-]*([a-e])(?![a-z])', nombre, re.I)
    return 'version_' + m.group(1).upper() if m else 'examen'


def descubre():
    vistos = {}
    for pag in PAGINAS:
        try: html = get(pag).decode('utf-8', 'replace')
        except Exception as e: print(f'· no se pudo leer {pag}: {e}'); continue
        for href in re.findall(r'''(?:href|src)\s*=\s*["']([^"']+?\.pdf)\s*["']''', html, re.I):
            url = urllib.parse.urljoin(pag, href.strip()).replace('http://https://', 'https://')
            url = re.sub(r'^https?://(www\.)?fcsuasd\.net/+', BASE, url)   # el sitio enlaza con y sin «www» y con «//»
            nombre = urllib.parse.unquote(url.rsplit('/', 1)[-1]).strip()
            if QUIERE.search(nombre) and not DESCARTA.search(nombre): vistos[urllib.parse.quote(url, safe=':/')] = nombre
    return vistos


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--listar', action='store_true'); a = ap.parse_args()
    fu = json.loads(FUENTES.read_text(encoding='utf-8')) if FUENTES.exists() else {'_nota': '', 'ficheros': []}
    conocidas = {f['url']: f for f in fu['ficheros']}
    for url, nombre in descubre().items():
        conocidas.setdefault(url, {'url': url, 'origen': 'fcsuasd'})
    ok = 0
    for url, f in sorted(conocidas.items()):
        nombre = urllib.parse.unquote(url.rsplit('/', 1)[-1])
        f.setdefault('anio', anio_de(nombre)); f.setdefault('tipo', tipo_de(nombre))
        if f['anio'] is None: print(f'· sin año en el nombre, se omite: {nombre}'); continue
        print(f"{f['anio']} · {f['tipo']:15} · {f.get('origen', '?'):8} · {nombre}")
        if a.listar: continue
        d = RAW / str(f['anio'])
        dest = d / re.sub(r'[^\w.\-]+', '_', nombre)
        if dest.exists(): f.setdefault('fichero', str(dest.relative_to(R))); continue
        try:
            b = get(url)
            if not b.startswith(b'%PDF'): raise ValueError('no es un PDF')
            d.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b); f.update(fichero=str(dest.relative_to(R)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest()); ok += 1
        except Exception as e:
            f['error'] = f'{type(e).__name__}: {e}'; print(f'  ✕ {f["error"]} (la Facultad ya no lo publica)' if '404' in str(e) else f'  ✕ {f["error"]}')
    fu['ficheros'] = sorted(conocidas.values(), key=lambda f: (f.get('anio') or 0, f['url']))
    if not a.listar: FUENTES.write_text(json.dumps(fu, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{ok} PDF descargados')
    return 0


if __name__ == '__main__':
    sys.exit(main())
