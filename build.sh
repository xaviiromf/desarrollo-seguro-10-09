#!/usr/bin/env bash
# Comando de build en Render (Build Command: ./build.sh). Start Command: gunicorn supermarket_project.wsgi:application
# El plan Free no tiene "pre-deploy command": por eso las migraciones corren aquí, como indica la guía de Django de Render.
set -o errexit -o nounset -o pipefail

pip install -r requirements.txt

# Tailwind se compila ANTES de collectstatic, para que el CSS final quede entre los estáticos publicados.
npm ci --prefix theme/static_src
npm run build --prefix theme/static_src

python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Alta inicial (bootstrap) opcional: solo si se definieron las variables temporales DJANGO_SUPERUSER_USERNAME,
# DJANGO_SUPERUSER_EMAIL y DJANGO_SUPERUSER_PASSWORD en Render. La contraseña nunca está en el repositorio.
# Después de confirmar el acceso, esas variables se eliminan de Render.
if [ -n "${DJANGO_SUPERUSER_USERNAME:-}" ]; then
  python manage.py createsuperuser --no-input || echo "createsuperuser no creó la cuenta (probablemente ya existe)."
fi
