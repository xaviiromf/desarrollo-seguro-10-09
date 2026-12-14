# Evaluación 4: API, despliegue en la nube y CI/CD

Backend Django (PastelMarket) publicado en Render con PostgreSQL en Neon, consumido por un cliente web local
desde otro origen, con integración y despliegue continuos en GitHub Actions.

## Dónde está cada cosa

| Ruta | Contenido |
|---|---|
| `shopping/api.py` | API REST, autenticación por token, permisos por dueño y `/healthz/` |
| `shopping/test_api.py` | 25 pruebas de la API (P1–P4, CORS y `/healthz/`); `shopping/tests.py` tiene las 44 anteriores |
| `supermarket_project/settings.py` | `REST_FRAMEWORK`, `CORS_ALLOWED_ORIGINS`, base por `DATABASE_URL`, HSTS |
| `.github/workflows/ci.yml` | CI: PR y push a `main`, PostgreSQL efímero, `check --deploy`, pruebas |
| `.github/workflows/cd.yml` | CD: deploy hook de Render solo tras CI exitoso en `main`, verificación en `/healthz/` |
| `build.sh`, `.python-version` | Build de Render (Tailwind → collectstatic → migrate) y versión de Python |
| `evaluacion_u4/cliente/` | Cliente web (HTML + JS) que consume la API desde otro origen |
| `evaluacion_u4/herramientas/lab_local.sh` | Levanta la API en :8000 y el cliente en :5500 (autorizado) y :5501 (no autorizado) |
| `evaluacion_u4/evidencia/` | Capturas y registros: `local/` (P1–P4), `ci/`, `cd/`, `render/`, `neon/` |
| `evaluacion_u4/informe/` | Informe final (PDF) y su generador |

## Laboratorio local (cliente y API en orígenes distintos)

```bash
cp .env.lab.example .env.lab   # completar SECRET_KEY y contraseñas ficticias de qa_ana / qa_beto
evaluacion_u4/herramientas/lab_local.sh
```

Abrir `http://localhost:5500` (origen autorizado) y `http://localhost:5501` (no autorizado) en el navegador, con DevTools
abierto en la pestaña Red. La base del laboratorio es `evaluacion_u4/lab_u4.sqlite3` (no se versiona).

## Endpoints

Autenticación: `Authorization: Token <clave>`. El token se obtiene en `/api/auth/token/` y se revoca en `/api/auth/logout/`.
Todas las respuestas son JSON. Los registros son privados de su dueño: un id ajeno responde 404, igual que uno inexistente.

| Método | Ruta | Requiere | Entrada | Respuestas |
|---|---|---|---|---|
| POST | `/api/auth/token/` | — | `username`, `password` | 200 `{token}` · 400 credenciales inválidas · 429 más de 5 intentos por minuto |
| POST | `/api/auth/logout/` | token | — | 204 (token borrado) · 401 |
| GET | `/api/lists/` | token | — | 200 listas propias con sus productos · 401 |
| POST | `/api/lists/` | token | `name`*, `description`, `priority` (1–3), `budget_limit` | 201 (dueño = usuario del token) · 400 · 401 |
| GET, PUT, PATCH, DELETE | `/api/lists/{id}/` | token y ser dueño | campos de la lista | 200 / 204 · 400 · 401 · 404 |
| GET | `/api/items/` | token | — | 200 productos de listas propias · 401 |
| POST | `/api/items/` | token | `shopping_list`* (propia), `name`*, `quantity`* (1–999), `unit_price` (≥ 0), `brand`, `category`, `has_unknown_price`, `is_purchased` | 201 · 400 (incluye lista ajena) · 401 |
| GET, PUT, PATCH, DELETE | `/api/items/{id}/` | token y ser dueño | campos del producto | 200 / 204 · 400 · 401 · 404 |
| GET | `/healthz/` | — | — | 200 `{status, database, revision}` · 503 si la base no responde |

## Despliegue en Render

| Ajuste | Valor |
|---|---|
| Runtime | Python 3 (versión en `.python-version`) |
| Build Command | `./build.sh` |
| Start Command | `gunicorn supermarket_project.wsgi:application` |
| Health Check Path | `/healthz/` |
| Auto-Deploy | Off (publica el workflow `cd.yml` mediante el deploy hook) |
| Variables | `SECRET_KEY`, `DATABASE_URL` (Neon) y `DEBUG=False`. El host público llega en `RENDER_EXTERNAL_HOSTNAME`, que Render inyecta y `settings.py` agrega a `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` |

Los valores secretos viven solo en Render (variables de entorno) y en GitHub (secret `RENDER_DEPLOY_HOOK_URL`
del environment `production`). La URL pública es la variable `RENDER_PUBLIC_URL` del mismo environment.

## Informe

`informe/Informe_Evaluacion4_Romero_Figueroa.pdf` es la entrega. Para regenerarlo desde la evidencia:

```bash
cd evaluacion_u4/informe
python diagrama.py https://pastelmarket.onrender.com Ohio "AWS us-east-2, Ohio" diagrama_arquitectura.svg
rsvg-convert -w 1700 diagrama_arquitectura.svg -o diagrama_arquitectura.png
python generar_informe.py                                    # -> informe.html
python generar_docx.py <Carta-1-vert.docx> informe.html Informe_Evaluacion4_Romero_Figueroa.docx /tmp/informe
soffice --headless --convert-to pdf Informe_Evaluacion4_Romero_Figueroa.docx
```
