#!/usr/bin/env python3
"""Genera flyer/index.html desde flyer/plantilla.html con las cifras del banco y del temario, y el QR de la app.
Uso: python3 scripts/flyer_build.py   (necesita el paquete qrcode). La imagen y el PDF se hacen con scripts/flyer_render.py."""
import json, pathlib, re, qrcode, qrcode.image.svg
R = pathlib.Path(__file__).resolve().parent.parent
URL = 'https://campusia-uasd.github.io/oraculoenurm/'
mil = lambda n: f'{n:,}'.replace(',', '.')
m = json.loads((R / 'temario' / 'temas.json').read_text(encoding='utf-8'))
d = json.loads((R / 'data' / 'enurm.json').read_text(encoding='utf-8'))
corto = {'Digestivo y Cirugía general': 'Digestivo y Cirugía', 'Neurología y Neurocirugía': 'Neurología', 'Traumatología y Cirugía ortopédica': 'Traumatología',
         'Enfermedades infecciosas y Microbiología': 'Infecciosas', 'Ginecología y Obstetricia': 'Ginecología', 'Endocrinología y Nutrición': 'Endocrinología'}
top = sorted(m['asignaturas'], key=lambda a: -a['prevision'])[:6]; mx = top[0]['prevision']
barras = '\n        '.join(f'<div class="bar"><span>{corto.get(a["nombre"], a["nombre"])}<em>{round(a["prevision"])}</em></span><i style="width:{a["prevision"] / mx * 100:.0f}%"></i></div>' for a in top)
qr = qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage, border=0).to_string().decode()
qr = re.sub(r'width="[^"]*" height="[^"]*" ', '', qr, count=1)
s = (R / 'flyer' / 'plantilla.html').read_text(encoding='utf-8')
for k, v in {'BARRAS': barras, 'QR': qr, 'NPREG': mil(len(d['preguntas'])), 'NASIG': str(len(m['asignaturas'])), 'NTEMAS': str(m['total_temas']),
             'NTARJ': mil(sum(len(t['tarjetas']) for a in m['asignaturas'] for t in a['temas']))}.items():
    s = s.replace('{{' + k + '}}', v)
(R / 'flyer' / 'index.html').write_text(s, encoding='utf-8')
print('flyer/index.html')
