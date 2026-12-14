"""Diagrama de arquitectura de la Evaluación 4 (SVG). Uso: python diagrama.py <url_render> <region_render> <region_neon> <salida.svg>"""
import sys
from html import escape

URL, REG_RENDER, REG_NEON, SALIDA = sys.argv[1:5]
W, H = 1700, 990
out = []


def caja(x, y, w, h, titulo, lineas=(), borde='#555', fondo='#fff', guion=False, secreto=False):
    dash = ' stroke-dasharray="8 5"' if guion else ''
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fondo}" stroke="{borde}" stroke-width="2"{dash}/>')
    tx = x + 16
    if secreto:
        out.append(f'<rect x="{x + 14}" y="{y + 12}" width="78" height="22" rx="5" fill="#f59e0b"/>'
                   f'<text x="{x + 53}" y="{y + 28}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">SECRETO</text>')
        tx = x + 102
    out.append(f'<text x="{tx}" y="{y + 29}" font-size="17" font-weight="700" fill="#111">{escape(titulo)}</text>')
    for i, linea in enumerate(lineas):
        out.append(f'<text x="{x + 16}" y="{y + 56 + i * 22}" font-size="14.5" fill="#333">{escape(linea)}</text>')


def flecha(puntos, color='#333', etiqueta='', ex=0, ey=0, guion=False, ancla='middle', girar=False):
    d = 'M ' + ' L '.join(f'{x} {y}' for x, y in puntos)
    dash = ' stroke-dasharray="7 5"' if guion else ''
    mid = color.replace('#', '')
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5"{dash} marker-end="url(#m{mid})"/>')
    if etiqueta:
        for i, parte in enumerate(etiqueta.split('\n')):
            rot = f' transform="rotate(-90 {ex} {ey})"' if girar else ''
            out.append(f'<text x="{ex}" y="{ey + i * 18}"{rot} font-size="14" fill="{color}" text-anchor="{ancla}" '
                       f'paint-order="stroke" stroke="#fff" stroke-width="5">{escape(parte)}</text>')


colores = ['#333', '#16a34a', '#dc2626', '#2563eb', '#b0234c']
marcadores = ''.join(
    f'<marker id="m{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>' for c in colores)

# Paneles
out.append(f'<text x="{W / 2}" y="40" font-size="24" font-weight="700" text-anchor="middle" fill="#111">'
           'PastelMarket: laboratorio local, CI/CD y despliegue</text>')
for x, titulo, borde, fondo in [(20, 'Laboratorio local (equipo del desarrollador)', '#2563eb', '#f3f8ff'),
                                (590, 'GitHub (código, CI y CD)', '#333', '#f6f6f6'),
                                (1160, 'Despliegue en la nube', '#b0234c', '#fff5f8')]:
    out.append(f'<rect x="{x}" y="62" width="520" height="880" rx="14" fill="{fondo}" stroke="{borde}" stroke-width="3"/>')
    out.append(f'<text x="{x + 260}" y="94" font-size="19" font-weight="700" text-anchor="middle" fill="{borde}">{escape(titulo)}</text>')

# Laboratorio local
caja(40, 115, 480, 200, 'Navegador con DevTools', borde='#2563eb')
caja(55, 160, 215, 135, 'Cliente web', ['http://localhost:5500', 'origen autorizado', '(CORS_ALLOWED_ORIGINS)'], borde='#16a34a')
caja(290, 160, 215, 135, 'Mismo cliente', ['http://localhost:5501', 'origen NO autorizado'], borde='#dc2626', guion=True)
caja(40, 470, 480, 100, 'API Django  http://localhost:8000', ['runserver · DEBUG=False · token · CORS solo en /api/'], borde='#2563eb')
caja(40, 640, 225, 95, 'SQLite del lab', ['lab_u4.sqlite3', '(no se versiona)'])
caja(285, 640, 235, 95, '.env.lab', ['SECRET_KEY y claves', 'ficticias (fuera de git)'], secreto=True)
caja(40, 800, 480, 95, 'Repositorio local', ['rama de trabajo → git push → pull request'])
flecha([(160, 295), (160, 470)], '#16a34a', 'fetch + Token\n200 · 201 · 400\n401 · 404', 170, 365, ancla='start')
flecha([(395, 295), (395, 470)], '#dc2626', 'bloqueado:\npreflight sin\nAllow-Origin', 405, 365, guion=True, ancla='start')
flecha([(152, 570), (152, 640)])
flecha([(400, 640), (400, 570)], '#333', 'lee', 410, 612, guion=True, ancla='start')

# GitHub
caja(610, 115, 480, 105, 'Repositorio xaviiromf/desarrollo-seguro-10-09', ['PR hacia main · protección de main:', 'pull request + check «tests» obligatorio'])
caja(610, 280, 480, 140, 'CI · ci.yml', ['disparo: pull_request y push a main', 'PostgreSQL 18 efímero en el runner (no Neon)',
                                        'pip install · check --deploy · makemigrations --check', 'collectstatic · 69 pruebas + cobertura'], borde='#2563eb')
caja(610, 490, 480, 125, 'CD · cd.yml', ['disparo: workflow_run de CI en main', 'solo si CI = success y evento = push',
                                        'POST deploy hook &ref=SHA · espera /healthz/'], borde='#b0234c')
caja(610, 690, 480, 110, 'Environment «production»', ['secret RENDER_DEPLOY_HOOK_URL (enmascarado)', 'variable RENDER_PUBLIC_URL'], secreto=True)
flecha([(520, 847), (565, 847), (565, 167), (610, 167)], '#333', 'git push / pull request', 559, 520, girar=True)
flecha([(850, 220), (850, 280)])
flecha([(850, 420), (850, 490)], '#2563eb', 'CI exitoso en main', 860, 460, ancla='start')
flecha([(850, 690), (850, 615)], '#333', 'lee el secret', 860, 658, guion=True, ancla='start')

# Nube
caja(1180, 115, 480, 225, f'Render · Web Service (Free, {REG_RENDER})', [
    'build: ./build.sh (pip · npm ci + Tailwind', '         · collectstatic · migrate)', 'start: gunicorn supermarket_project.wsgi',
    f'HTTPS: {URL}', 'Auto-Deploy: Off · health check: /healthz/'], borde='#b0234c')
caja(1370, 400, 290, 130, 'Variables de Render', ['SECRET_KEY · DATABASE_URL', 'DEBUG=False · ALLOWED_HOSTS', 'CSRF_TRUSTED_ORIGINS'], secreto=True)
caja(1180, 610, 480, 100, f'Neon · PostgreSQL (Free, {REG_NEON})', ['conexión TLS (sslmode=require)', 'credenciales solo en DATABASE_URL de Render'], borde='#16a34a')
caja(1180, 800, 480, 95, 'Usuarios en Internet', ['navegador → HTTPS → Render (CORS cerrado en producción)'])
flecha([(1240, 340), (1240, 610)], '#16a34a', 'DATABASE_URL\n(TLS)', 1250, 470, ancla='start')
flecha([(1515, 400), (1515, 340)], '#333', 'se inyectan al iniciar', 1525, 375, guion=True, ancla='start')
flecha([(1090, 552), (1135, 552), (1135, 300), (1180, 300)], '#b0234c', 'POST deploy hook', 1129, 430, girar=True)
flecha([(1180, 250), (1110, 250), (1110, 575), (1090, 575)], '#2563eb', '', 0, 0, guion=True)
out.append('<text x="1104" y="235" font-size="14" fill="#2563eb" text-anchor="end" paint-order="stroke" stroke="#fff" stroke-width="5">GET /healthz/</text>')
flecha([(1090, 140), (1180, 140)], '#333', 'clona el SHA', 1135, 132)
flecha([(1665, 800), (1665, 230), (1660, 230)], '#333')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="Noto Sans, DejaVu Sans, Liberation Sans, sans-serif"><defs>{marcadores}</defs>'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + ''.join(out) +
       '<text x="20" y="975" font-size="14" fill="#555">SECRETO = lugar donde se guardan valores sensibles; '
       'ninguno se guarda en el repositorio ni en el código.</text></svg>')
open(SALIDA, 'w', encoding='utf-8').write(svg)
print('ok', SALIDA)
