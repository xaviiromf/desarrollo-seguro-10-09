#!/usr/bin/env bash
# Laboratorio local de la Evaluación 4: API Django en :8000 y el mismo cliente servido desde dos orígenes.
#   http://localhost:5500  -> origen autorizado en CORS_ALLOWED_ORIGINS
#   http://localhost:5501  -> origen NO autorizado (misma página, para comparar en DevTools)
# Usa los valores de .env.lab (SECRET_KEY y contraseñas de qa_ana / qa_beto) y una base SQLite propia del laboratorio.
# Ctrl+C detiene los tres procesos.
set -euo pipefail
cd "$(dirname "$0")/../.."

[ -f .env.lab ] || { echo "Falta .env.lab (copiar .env.lab.example y completar)"; exit 1; }
set -a; . ./.env.lab; set +a
export CORS_ALLOWED_ORIGINS=http://localhost:5500
export DATABASE_URL="sqlite:///$PWD/evaluacion_u4/lab_u4.sqlite3"
PY=${PY:-venv/bin/python}

$PY manage.py migrate --noinput
$PY manage.py crear_cuentas_prueba

trap 'kill 0' EXIT
$PY manage.py runserver 127.0.0.1:8000 --noreload &
python3 -m http.server 5500 --bind 127.0.0.1 --directory evaluacion_u4/cliente &
python3 -m http.server 5501 --bind 127.0.0.1 --directory evaluacion_u4/cliente &
wait
