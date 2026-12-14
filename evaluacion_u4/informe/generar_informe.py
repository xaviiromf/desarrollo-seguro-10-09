"""Genera informe.html a partir de la evidencia en evaluacion_u4/evidencia/.

Uso: python generar_informe.py   ->  evaluacion_u4/informe/informe.html
Luego: generar_docx.py (plantilla institucional) y LibreOffice para el PDF (ver README de la carpeta).
"""
import html
import json
import pathlib

AQUI = pathlib.Path(__file__).parent
EVI = AQUI.parent / "evidencia"
REPO = "https://github.com/xaviiromf/desarrollo-seguro-10-09"
URL = "https://pastelmarket.onrender.com"
SHA = "9f1dab81849bd4056bd67a2950171e3865b51014"
SHA_ANTES = "814353047d67b190b26f35bc57826c63bb25eb91"
PR_OK, PR_FALLA = f"{REPO}/pull/2", f"{REPO}/pull/3"
CI_MAIN, CD_RUN = f"{REPO}/actions/runs/49342903146", f"{REPO}/actions/runs/49343164667"
CI_FALLA, CI_ARREGLO = f"{REPO}/actions/runs/49343688376", f"{REPO}/actions/runs/49344214555"
FECHA = "14-12-2026"


def e(t):
    return html.escape(str(t))


def a(u, texto=None):
    return f'<a href="{u}">{e(texto or u)}</a>'


def tabla(cabecera, filas, clase=""):
    th = "".join(f"<th>{c}</th>" for c in cabecera)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<table class="{clase}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


def img(ruta, pie):
    assert (AQUI / ruta).exists(), ruta  # no se cita evidencia que no existe
    return f'<figure><img src="{ruta}" style="width:100%"><figcaption>{pie}</figcaption></figure>'


def codigo(texto, titulo=""):
    t = f'<div class="code-title">{titulo}</div>' if titulo else ""
    return f'{t}<pre class="code">{e(texto)}</pre>'


def ev(ruta):
    return f"../evidencia/{ruta}"


def healthz(ruta):
    return json.loads((EVI / ruta).read_text())["revision"]


# ---------------------------------------------------------------- secciones
def portada():
    return f"""
<section class="portada">
  <div class="kicker">Desarrollo Seguro · Evaluación Nº 4</div>
  <h1>API, despliegue en la nube y CI/CD</h1>
  <p class="sub">Informe técnico · Aplicación «PastelMarket» (listas de compras)</p>
  {tabla(["", ""], [
      ["Integrantes", "Xavier Romero · Alejandro Figueroa"],
      ["Fecha", FECHA],
      ["Backend publicado (HTTPS)", a(URL)],
      ["Repositorio", f'{a(REPO)} (público)'],
      ["Rama y commit entregado", f"Rama <code>main</code>, commit <code>{SHA[:7]}</code> ({SHA}), el mismo que publica Render y devuelve <code>/healthz/</code>"],
  ], "ficha")}
</section>"""


def s1():
    return f"""
<h2>1. Identificación y alcance</h2>
<p>Continuamos el CRUD del semestre: una aplicación Django en la que cada usuario crea listas de compras y les agrega productos con cantidad y precio en pesos chilenos. En esta evaluación le agregamos una API REST con autenticación por token, la consumimos desde un cliente web local en otro origen con CORS restringido, publicamos solo el backend en Render con PostgreSQL en Neon y automatizamos pruebas (CI) y publicación (CD) con GitHub Actions.</p>
{tabla(["Elemento", "Detalle"], [
    ["Integrantes", "Xavier Romero · Alejandro Figueroa (aportes al final de esta sección)"],
    ["Funcionalidades", "Registro e inicio de sesión; listas privadas por usuario con prioridad y presupuesto; productos con cantidad (1–999), precio en CLP o «sin precio», marca y categoría; duplicar y exportar listas; administración de Django"],
    ["Novedades de esta unidad", "API REST (<code>/api/</code>), cliente web local, CORS por lista de orígenes, <code>/healthz/</code>, despliegue en Render + Neon, workflows <code>ci.yml</code> y <code>cd.yml</code>"],
    ["Backend publicado", a(URL)],
    ["Repositorio y rama", f"{a(REPO)}, rama <code>main</code> (protegida). El trabajo se hizo en la rama <code>evaluacion-u4</code> y entró por el {a(PR_OK, 'PR #2')}"],
    ["Commit entregado", f"<code>{SHA}</code>. Este informe y su evidencia se agregan después en un commit solo de documentación, que sigue el mismo camino PR → CI → CD"],
    ["Qué queda fuera", "No se repiten SonarQube, ZAP ni Docker (lo indica la guía). El cliente web no se publica: corre solo en local"],
])}
<h3>Aporte de cada integrante</h3>
{tabla(["Integrante", "Aporte técnico"], [
    ["Xavier Romero", "API REST, permisos y validación; cliente web local y laboratorio de orígenes; pruebas automatizadas; workflows de CI y CD; despliegue en Render y Neon; captura de evidencia"],
    ["Alejandro Figueroa", "Diseño de los casos P1–P4 y revisión de sus resultados; revisión del diagrama de arquitectura; investigación de los límites de los planes gratuitos; redacción y revisión del informe"],
])}"""


def s2():
    return f"""
<h2>2. Arquitectura y despliegue</h2>
<p>El diagrama separa los tres entornos. A la izquierda, el <b>laboratorio local</b>: la API corre en <code>http://localhost:8000</code> con una base SQLite propia y el mismo cliente web se sirve desde dos orígenes, uno autorizado (<code>:5500</code>) y otro no (<code>:5501</code>). Al centro, <b>GitHub</b>: el repositorio, el workflow de CI (con un PostgreSQL efímero, nunca Neon) y el de CD, que es el único que llama al deploy hook. A la derecha, la <b>nube</b>: Render compila y ejecuta Django y se conecta por TLS a Neon. Las etiquetas «SECRETO» marcan los tres lugares donde viven valores sensibles: <code>.env.lab</code> en el equipo (fuera de git), el environment <code>production</code> de GitHub y las variables de Render.</p>
<figure><img src="diagrama_arquitectura.png" style="width:100%"><figcaption>Figura 1. Arquitectura: laboratorio local, GitHub Actions (CI/CD) y despliegue en Render + Neon, con la ubicación de los secretos.</figcaption></figure>
{img(ev("render/r01_backend_https_publico.png"), f"Figura 2. Backend funcionando en {URL} con sesión del administrador. La página carga el CSS de Tailwind compilado en el build (los estilos se ven aplicados), lo que comprueba que los estáticos funcionan con DEBUG=False. La lista que aparece es el registro de persistencia de la sección 4.")}
<h3>Configuración de Render</h3>
{tabla(["Ajuste", "Valor", "Por qué"], [
    ["Tipo y plan", "Web Service, Python 3, Free, región Ohio", "Neon quedó en AWS us-east-2 (Ohio): misma región para menor latencia"],
    ["Rama", "<code>main</code>", "Solo se publica código que pasó por PR y CI"],
    ["Build Command", "<code>./build.sh</code>", "<code>pip install</code> → <code>npm ci</code> + Tailwind → <code>collectstatic</code> → <code>migrate</code>. Tailwind va antes de <code>collectstatic</code> para que el CSS final quede entre los estáticos"],
    ["Start Command", "<code>gunicorn supermarket_project.wsgi:application</code>", "Servidor WSGI de producción; WhiteNoise sirve los estáticos"],
    ["Auto-Deploy", "Off", "Un push a <code>main</code> no publica nada por sí solo: publica <code>cd.yml</code> después de CI"],
    ["Health Check Path", "<code>/healthz/</code>", "Render solo da por vivo un deploy si la app responde y la base contesta"],
    ["Variables", "<code>SECRET_KEY</code>, <code>DATABASE_URL</code>, <code>DEBUG=False</code>", "Valores ocultos en el panel. El host público llega en <code>RENDER_EXTERNAL_HOSTNAME</code>, que Render inyecta y <code>settings.py</code> agrega a <code>ALLOWED_HOSTS</code> y <code>CSRF_TRUSTED_ORIGINS</code>"],
], "small")}
<p><b>DEBUG=False.</b> <code>settings.py</code> lo lee de la variable <code>DEBUG</code> y por defecto es <code>False</code>; en Render se fijó explícitamente. Con eso, un error no muestra trazas ni configuración: comprobamos que una ruta inexistente devuelve la página 404 genérica (179 bytes, sin traceback) y que <code>/healthz/</code> no expone detalles cuando la base falla. Además rigen las protecciones de producción: redirección a HTTPS (301), HSTS, cookies <code>Secure</code> y <code>HttpOnly</code>, CSP y <code>X-Frame-Options: DENY</code>, verificadas en las cabeceras de la URL pública. CI ejecuta <code>check --deploy --fail-level WARNING</code> en cada cambio para que ninguna de estas opciones se pierda.</p>
<div>
{img(ev("render/r02_config_build_start.png"), "Figura 3. Fuente, rama <code>main</code> y Build Command <code>./build.sh</code>. El correo de la cuenta se tapó.")}
{img(ev("render/r06_autodeploy_off_y_hook_oculto.png"), "Figura 4. Start Command con gunicorn, Auto-Deploy en Off y el deploy hook enmascarado.")}
</div>
<div>
{img(ev("render/r03_variables_entorno_ocultas.png"), "Figura 5. Solo tres variables en Render, con los valores ocultos. Las del administrador temporal ya se eliminaron.")}
{img(ev("render/r07_health_check.png"), "Figura 6. Health Check Path configurado en <code>/healthz/</code>.")}
</div>
{img(ev("render/r08b_build_log_tailwind_collectstatic_migrate.png"), "Figura 7. Log del build del commit 9f1dab8: Tailwind compila el CSS («Done in 619ms»), luego <code>collectstatic</code> copia 162 archivos y <code>migrate</code> corre contra Neon. El encabezado muestra que lo disparó el deploy hook.")}
<h3>Alta inicial del administrador</h3>
<p><code>build.sh</code> ejecuta <code>createsuperuser --no-input</code> solo si existe la variable <code>DJANGO_SUPERUSER_USERNAME</code>. Django toma la contraseña de <code>DJANGO_SUPERUSER_PASSWORD</code>; nunca está escrita en el script ni en el repositorio. Definimos las tres variables temporales en Render, el primer deploy creó la cuenta <code>admin_u4</code> («Superuser created successfully» en el log), confirmamos el acceso al panel y luego eliminamos las variables (figura 5). Las cuentas usadas son ficticias.</p>
{img(ev("render/r05_admin_bootstrap_acceso.png"), "Figura 8. Acceso confirmado al administrador en producción con la cuenta creada por el bootstrap, antes de retirar las variables temporales.")}
<h3>Límites de los planes gratuitos</h3>
{tabla(["Servicio", "Restricción", "Efecto en el proyecto"], [
    ["Render Free", "Se suspende tras 15 min sin tráfico y despierta en ~1 min", "La primera petición tras un rato tarda; CD espera hasta 20 min en <code>/healthz/</code>"],
    ["Render Free", "750 horas al mes por workspace; 0,1 CPU y 512 MB", "Suficiente para una demostración, no para carga real"],
    ["Render Free", "Sin shell, sin pre-deploy command ni disco persistente; sistema de archivos efímero; puede reiniciarse en cualquier momento", "Las migraciones corren en el build; nada se guarda en disco: los datos viven en Neon"],
    ["Render Free", "Rollback solo a los 2 deploys anteriores", "La trazabilidad completa queda en GitHub (commits y ejecuciones de CI/CD)"],
    ["Neon Free", "1 GB de almacenamiento por proyecto, 100 CU-hora al mes por proyecto, 5 GB de transferencia", "Holgado para los datos de prueba"],
    ["Neon Free", "Escala a cero tras 5 min sin uso (no se puede desactivar)", "La primera consulta tras una pausa suma unos cientos de milisegundos"],
    ["Neon Free", "Historial de restauración de 6 horas", "No sirve como respaldo de largo plazo"],
], "small")}"""


def s3():
    return f"""
<h2>3. API y cliente local</h2>
<p>La API usa Django REST Framework. <b>Autenticación:</b> el cliente envía usuario y contraseña a <code>/api/auth/token/</code> y recibe un token, que adjunta después en la cabecera <code>Authorization: Token …</code>. No se usan cookies de sesión en la API, por lo que CORS se configuró sin credenciales y CSRF no aplica a estas peticiones. <b>Permisos:</b> todo exige usuario autenticado y cada consulta filtra por dueño, así que una lista o producto ajeno responde 404, igual que uno inexistente. <b>Validación:</b> la hacen los serializadores en el servidor (cantidad 1–999, precio ≥ 0, nombre obligatorio, lista de destino propia). El inicio de sesión admite 5 intentos por minuto por cliente.</p>
{tabla(["Método", "Ruta", "Requiere", "Entrada", "Respuestas"], [
    ["POST", "<code>/api/auth/token/</code>", "—", "<code>username</code>, <code>password</code>", "200 token · 400 credenciales inválidas · 429 límite de intentos"],
    ["POST", "<code>/api/auth/logout/</code>", "token", "—", "204 token borrado · 401"],
    ["GET / POST", "<code>/api/lists/</code>", "token", "<code>name</code>*, <code>description</code>, <code>priority</code> 1–3, <code>budget_limit</code>", "200 listas propias · 201 (dueño = usuario del token) · 400 · 401"],
    ["GET, PUT, PATCH, DELETE", "<code>/api/lists/{{id}}/</code>", "token y dueño", "campos de la lista", "200 / 204 · 400 · 401 · 404"],
    ["GET / POST", "<code>/api/items/</code>", "token", "<code>shopping_list</code>* (propia), <code>name</code>*, <code>quantity</code>* 1–999, <code>unit_price</code> ≥ 0, <code>brand</code>, <code>category</code>, <code>has_unknown_price</code>, <code>is_purchased</code>", "200 · 201 · 400 (incluye lista ajena) · 401"],
    ["GET, PUT, PATCH, DELETE", "<code>/api/items/{{id}}/</code>", "token y dueño", "campos del producto", "200 / 204 · 400 · 401 · 404"],
    ["GET", "<code>/healthz/</code>", "—", "—", "200 <code>{{status, database, revision}}</code> · 503 sin detalles"],
], "xs")}
<p><b>Registros privados:</b> las listas y sus productos pertenecen a un único usuario; nadie más puede verlos, editarlos, borrarlos ni agregarles productos. <b>Laboratorio:</b> <code>evaluacion_u4/herramientas/lab_local.sh</code> levanta la API en <code>:8000</code> con <code>DEBUG=False</code> y <code>CORS_ALLOWED_ORIGINS=http://localhost:5500</code>, y sirve el cliente en <code>:5500</code> y <code>:5501</code>. Las cuentas de prueba son dos usuarios normales, <code>qa_ana</code> y <code>qa_beto</code>, con contraseñas ficticias fuera del repositorio. El cliente guarda el token solo en memoria, vacía el campo de contraseña antes de enviarla y muestra método, URL y estado de cada petición.</p>

<h3>P1. Consulta y escritura válidas, y entrada inválida</h3>
<p>Con <code>qa_ana</code> en el origen autorizado: <code>POST /api/auth/token/</code> → 200, <code>GET /api/lists/</code> → 200 con su lista, <code>POST /api/items/</code> (Pan × 2, $1.500) → 201 y la nueva consulta muestra el producto. Luego intentamos crear productos con cantidad 0 y 1000: ambos <code>POST /api/items/</code> devuelven 400 con el mensaje del validador. Para comprobar que no hubo cambios contamos los productos en la base del laboratorio antes y después: 4 y 4. La consulta posterior en el cliente tampoco muestra los productos rechazados.</p>
<div>
{img(ev("local/p1_01_consulta_y_escritura.png"), "Figura 9. P1 válido: login, consulta (GET 200) y escritura (POST 201) desde http://localhost:5500.")}
{img(ev("local/p1_02_respuesta_201.png"), "Figura 10. Respuesta del POST 201: el producto creado con su id y la lista propia.")}
</div>
<div>
{img(ev("local/p1_03_entrada_invalida_400.png"), "Figura 11. P1 inválido: cantidades 1000 y 0 rechazadas con 400; la lista sigue igual.")}
{img(ev("local/p1_04_respuesta_400.png"), "Figura 12. Cuerpo del 400: «Asegúrese de que este valor es mayor o igual a 1».")}
</div>
{codigo((EVI / "local/p1_conteo_base.txt").read_text().strip(), "evidencia/local/p1_conteo_base.txt")}

<h3>P2. Origen autorizado frente a origen no autorizado</h3>
<p>Desde <code>http://localhost:5500</code>, el navegador envía primero la petición preliminar <code>OPTIONS</code> y la API responde <code>Access-Control-Allow-Origin: http://localhost:5500</code>, sin <code>Allow-Credentials</code>; luego hace la petición real. Desde <code>http://localhost:5501</code>, el mismo cliente y la misma API: la preliminar responde 200 pero <b>sin</b> <code>Access-Control-Allow-Origin</code>, así que el navegador bloquea la petición. El <code>POST</code> de login nunca llega a enviarse (DevTools lo marca «Error de CORS» y el log del servidor muestra solo el <code>OPTIONS</code>). Un <code>GET</code> simple sí llega al servidor, que responde 401 porque no hay token, pero el navegador no deja que el JavaScript lea la respuesta. CORS no reemplaza la autenticación: decide qué páginas de otros orígenes pueden leer las respuestas desde el navegador. En producción la lista de orígenes está vacía; lo comprobamos con una preliminar desde <code>localhost:5500</code> hacia Render, que no recibió permiso.</p>
<div>
{img(ev("local/p2_01_origen_autorizado_preflight.png"), "Figura 13. Origen autorizado (5500): la preliminar devuelve Access-Control-Allow-Origin: http://localhost:5500.")}
{img(ev("local/p2_02_origen_no_autorizado_red.png"), "Figura 14. Origen no autorizado (5501): el POST de login queda en «Error de CORS» y el GET muestra 401.")}
</div>
<div>
{img(ev("local/p2_03_preflight_sin_allow_origin.png"), "Figura 15. Preliminar desde 5501: 200 pero sin cabeceras Access-Control-Allow-*.")}
{img(ev("local/p2_04_consola_cors.png"), "Figura 16. Consola: «blocked by CORS policy… No 'Access-Control-Allow-Origin' header».")}
</div>

<h3>P3. Usuario anónimo y credenciales inválidas</h3>
<p>Sin token, <code>GET /api/lists/</code>, <code>GET /api/lists/1/</code> y <code>POST /api/items/</code> responden 401 «Las credenciales de autenticación no se proveyeron» y no se crea nada. Con contraseña incorrecta, <code>/api/auth/token/</code> responde 400 sin entregar token; al sexto intento en un minuto responde 429.</p>
<div>
{img(ev("local/p3_01_anonimo_401.png"), "Figura 17. P3 anónimo: lectura y escritura rechazadas con 401.")}
{img(ev("local/p3_02_credenciales_invalidas_y_limite.png"), "Figura 18. P3 credenciales inválidas: cinco 400 y luego 429 por límite de intentos.")}
</div>

<h3>P4. Usuario sin permiso sobre un recurso</h3>
<p>Con <code>qa_beto</code> cambiamos el identificador a mano para apuntar a la lista 1 de <code>qa_ana</code>. <code>GET /api/lists/1/</code> → 404 «No encontrado.», sin nombres de modelos ni pistas de que el recurso existe. <code>POST /api/items/</code> con <code>shopping_list: 1</code> → 400 (la lista no está entre las suyas). Su listado solo muestra su propia lista. El estado de la base quedó igual: la lista 1 de <code>qa_ana</code> conservó sus 3 productos.</p>
<div>
{img(ev("local/p4_01_sin_permiso_404_400.png"), "Figura 19. P4: qa_beto recibe 404 al leer la lista ajena y 400 al escribir en ella.")}
{img(ev("local/p4_02_solo_listas_propias.png"), "Figura 20. P4: qa_beto solo ve su lista #2; la de qa_ana no aparece.")}
</div>
{codigo((EVI / "local/p4_estado_base.txt").read_text().strip(), "evidencia/local/p4_estado_base.txt")}"""


def s4():
    antes, despues = healthz("neon/n02_healthz_antes.json"), healthz("neon/n03_healthz_despues.json")
    assert antes == SHA_ANTES and despues == SHA
    return f"""
<h2>4. PostgreSQL en Neon</h2>
<p><b>Conexión.</b> <code>settings.py</code> arma <code>DATABASES</code> con <code>env.db_url('DATABASE_URL')</code> de django-environ, que traduce la URL al motor PostgreSQL de Django; el driver es psycopg 3. La URL tiene la forma <code>postgresql://pastelmarket_owner:••••@ep-…us-east-2.aws.neon.tech/pastelmarket?sslmode=require&amp;channel_binding=require</code>: exige TLS y SCRAM con channel binding, que evita que un intermediario reutilice la autenticación. Comprobamos desde Django que la conexión usa TLS (<code>ssl_in_use = True</code>). Usamos un rol dueño de una base propia del proyecto, no el usuario administrador de Neon.</p>
<p><b>Dónde está <code>DATABASE_URL</code>.</b> Solo en la variable de entorno de Render, oculta en el panel (figura 5). No está en el repositorio, en GitHub ni en el workflow de CD, que no la necesita: CD solo llama al deploy hook y consulta <code>/healthz/</code>. CI usa su propia base temporal (sección 5).</p>
<p><b>Persistencia tras un redespliegue.</b> Con la revisión <code>{antes[:7]}</code> publicada, creamos desde el administrador la lista «Registro de persistencia U4». Después, el flujo de CD publicó <code>{despues[:7]}</code>: Render construyó una instancia nueva, con disco nuevo, y el log muestra «No migrations to apply», porque las tablas ya estaban en Neon. El registro siguió disponible con la misma fecha de creación, y la tabla en la consola de Neon lo muestra directamente. Como el sistema de archivos de Render es efímero, el dato solo pudo haber sobrevivido en Neon.</p>
<div>
{img(ev("neon/n02_registro_persistencia_antes.png"), f"Figura 21. Antes: registro creado el 14-12-2026 13:59 con la revisión {antes[:7]} publicada.")}
{img(ev("neon/n03_registro_persistencia_despues.png"), f"Figura 22. Después del redespliegue a {despues[:7]}: el mismo registro sigue en el administrador.")}
</div>
{img(ev("neon/n04_tabla_en_neon.png"), "Figura 23. Consola de Neon (proyecto pastelmarket, rama production): la fila está en la tabla shopping_shoppinglist.")}
{codigo("antes:   " + (EVI / "neon/n02_healthz_antes.json").read_text().strip() + "\ndespués: " + (EVI / "neon/n03_healthz_despues.json").read_text().strip(), "/healthz/ antes y después del redespliegue (evidencia/neon/)")}"""


PRUEBAS = [
    ("P1 válida", "test_login_entrega_token_y_permite_consultar_las_listas_propias", "Login entrega token y con él se consulta la lista propia (200)"),
    ("P1 válida", "test_crear_producto_en_lista_propia", "POST de un producto en lista propia → 201 y queda en la base"),
    ("P1 válida", "test_crear_lista_queda_asignada_al_usuario_autenticado_aunque_envie_otro_dueno", "El dueño de una lista nueva es siempre el usuario del token, aunque el cuerpo diga otro"),
    ("P1 válida", "test_logout_invalida_el_token", "Tras el logout, el token deja de servir (401)"),
    ("P1 inválida", "test_cantidad_cero_se_rechaza / _sobre_el_maximo_", "Cantidad 0 o 1000 → 400 y la cantidad de productos no cambia"),
    ("P1 inválida", "test_nombre_vacio_se_rechaza / test_precio_negativo_se_rechaza", "Nombre vacío o precio negativo → 400 sin crear nada"),
    ("P1 inválida", "test_edicion_invalida_no_modifica_el_producto", "Un PATCH inválido → 400 y el producto conserva sus valores"),
    ("P3 sin autenticación", "test_anonimo_no_puede_leer / _escribir", "Sin token: 401 al leer y al escribir; no se crea nada"),
    ("P3 sin autenticación", "test_token_inventado_se_rechaza", "Un token inexistente → 401"),
    ("P3 sin autenticación", "test_contrasena_incorrecta_no_entrega_token", "Contraseña errónea → 400 y no se emite token"),
    ("P3 sin autenticación", "test_intentos_de_login_repetidos_se_limitan", "El sexto intento en un minuto → 429"),
    ("P4 sin permiso", "test_no_ve_listas_ajenas_en_el_listado", "El listado solo trae listas propias"),
    ("P4 sin permiso", "test_leer_lista_ajena_por_id_responde_404_sin_nombres_internos", "Id ajeno → 404 genérico, sin el nombre del modelo"),
    ("P4 sin permiso", "test_editar_producto_ajeno_responde_404_y_no_cambia", "PATCH a un producto ajeno → 404 y el producto no cambia"),
    ("P4 sin permiso", "test_borrar_lista_ajena_responde_404_y_no_borra", "DELETE de lista ajena → 404 y la lista sigue"),
    ("P4 sin permiso", "test_agregar_producto_a_lista_ajena_se_rechaza / test_mover_producto_propio_a_lista_ajena_se_rechaza", "Crear o mover un producto a una lista ajena → 400"),
    ("P2 CORS", "test_origen_autorizado_recibe_permiso / test_origen_no_autorizado_no_recibe_cabeceras / test_cors_no_se_aplica_fuera_de_la_api", "Solo el origen configurado recibe Access-Control-Allow-Origin (sin credenciales), y solo bajo /api/"),
    ("/healthz/", "test_informa_base_disponible_y_revision / test_base_caida_responde_503_sin_detalles", "200 con la revisión publicada y sin caché; 503 sin detalles internos si la base falla"),
]


def s5():
    return f"""
<h2>5. Pruebas y CI</h2>
<p>Agregamos 25 pruebas de la API en <code>shopping/test_api.py</code> a las 44 que ya existían de las vistas, modelos y autenticación web. En total son 69. Cubren los cuatro comportamientos que pide la guía (operación válida, entrada inválida, sin autenticación y sin permiso), además de CORS y <code>/healthz/</code>. Cada prueba crea sus propios usuarios (<code>ana</code> y <code>beto</code>) y datos.</p>
{tabla(["Caso", "Prueba", "Qué comprueba"], [[c, f"<code>{n}</code>", q] for c, n, q in PRUEBAS], "xs")}
<p>Para comprobar que las pruebas detectan fallas reales, quitamos en local el filtro por dueño de los productos: la prueba P4 de edición falló. Repetimos el mismo ejercicio en CI en la sección 6.</p>
<h3>Workflow de CI (<code>.github/workflows/ci.yml</code>)</h3>
<p><b>Disparadores:</b> <code>pull_request</code> hacia <code>main</code> y <code>push</code> a <code>main</code>. <b>Permisos:</b> <code>contents: read</code>. Las acciones están fijadas por SHA y el checkout no deja credenciales guardadas. <b>Pasos:</b> instalar dependencias → generar un <code>SECRET_KEY</code> aleatorio y enmascarado → <code>check --deploy --fail-level WARNING</code> (comprueba la configuración de producción) → <code>makemigrations --check</code> → <code>collectstatic</code> → las 69 pruebas con cobertura.</p>
<p><b>Aislamiento de la base.</b> El job levanta un contenedor <code>postgres:18</code> (la misma versión que Neon) dentro del runner, con usuario y clave desechables <code>ci</code>/<code>ci</code>, y define <code>DATABASE_URL=postgres://ci:ci@localhost:5432/ci</code>. Django crea sobre él la base <code>test_ci</code> y la destruye al terminar. El job de CI no tiene acceso a ningún secreto de Neon ni de Render: el environment <code>production</code> solo lo usa CD. Al usar PostgreSQL y no SQLite, las pruebas también ejercitan las restricciones y tipos del motor que usa producción.</p>
<p><b>Check que habilita la integración.</b> La protección de <code>main</code> exige pull request, exige que el check <code>tests</code> haya pasado sobre la última versión de la rama y prohíbe push forzado y borrado. Estas reglas también se aplican a los administradores.</p>
{img(ev("ci/c01_pr2_checks_y_merge.png"), "Figura 24. PR #2: commits con su CI aprobado (✓; los dos primeros son anteriores al workflow) y la fusión en main como 9f1dab8 con «1 check passed».")}
<div>
{img(ev("ci/c03a_ci_main_pasos.png"), "Figura 25. CI en el push a main (9f1dab8): instala dependencias, check --deploy sin problemas, sin migraciones pendientes.")}
{img(ev("ci/c03b_ci_main_resultado_pruebas.png"), "Figura 26. Mismo run: «Ran 69 tests… OK» sobre la base test_ci y el informe de cobertura.")}
</div>
{img(ev("ci/c07_proteccion_main_check_obligatorio.png"), "Figura 27. Protección de main: el status check «tests» es obligatorio y la rama debe estar al día antes de fusionar.")}"""


def s6():
    falla = (EVI / "cd/d05_practica_no_publicada.txt").read_text().strip()
    return f"""
<h2>6. CD y trazabilidad</h2>
<h3>Workflow de CD (<code>.github/workflows/cd.yml</code>)</h3>
{tabla(["Aspecto", "Cómo está resuelto"], [
    ["Disparador", "<code>workflow_run</code> cuando el workflow «CI» termina en la rama <code>main</code>"],
    ["Condiciones", "El job corre solo si <code>conclusion == 'success'</code> y el evento original fue <code>push</code>. Un PR, aunque pase, no publica; un CI fallido no publica"],
    ["Qué publica", "El SHA exacto que aprobó CI (<code>workflow_run.head_sha</code>), enviado al hook como <code>&amp;ref=SHA</code>. Así Render no toma «lo último de main»"],
    ["Secretos y variables", "Environment <code>production</code>, restringido a ramas protegidas: secret <code>RENDER_DEPLOY_HOOK_URL</code> (GitHub lo enmascara) y variable <code>RENDER_PUBLIC_URL</code>. Sin credenciales de Neon"],
    ["Permisos", "<code>permissions: {{}}</code>: el job no recibe permisos del <code>GITHUB_TOKEN</code>. La concurrencia <code>cd-production</code> evita dos despliegues a la vez"],
    ["Verificación", "Consulta <code>/healthz/</code> cada 15 s, hasta 20 min (el plan Free puede estar dormido), hasta que <code>revision</code> sea el SHA aprobado y <code>database</code> sea <code>ok</code>. Si no ocurre, el job falla"],
])}
<p><code>/healthz/</code> ejecuta <code>SELECT 1</code> contra la base y devuelve <code>status</code>, <code>database</code> y <code>revision</code>. Este último sale de <code>RENDER_GIT_COMMIT</code>, que Render define en cada deploy. Responde sin caché y, si la base falla, devuelve 503 con <code>database: error</code>, sin mensajes internos.</p>
<div>
{img(ev("cd/d06_entorno_production.png"), "Figura 28. Environment production: solo ramas protegidas (main); el secret del hook sin valor visible y la URL pública como variable.")}
{img(ev("cd/d00_actions_ci_y_cd.png"), "Figura 29. Historial de Actions: CI de los PR, CI del push a main, CD y las dos ejecuciones de la rama de práctica.")}
</div>
<h3>Caso exitoso: del PR a la revisión publicada</h3>
{tabla(["Paso", "Evidencia", "Resultado"], [
    ["1. Commit aprobado", a(PR_OK, "PR #2"), f"Fusionado en main como <code>{SHA[:7]}</code> tras pasar el check <code>tests</code>"],
    ["2. CI en main", a(CI_MAIN, "CI run 49342903146"), "Push a main: 69 pruebas OK (figuras 25 y 26)"],
    ["3. CD", a(CD_RUN, "CD run 49343164667"), f"Render respondió HTTP 200 al hook para <code>{SHA[:7]}</code>; en el intento 5, <code>/healthz/</code> informó el SHA nuevo"],
    ["4. Render", "Events / Deploys", f"«Deploy started for {SHA[:7]}… Triggered via Deploy Hook» y luego «Deploy live»"],
    ["5. Revisión publicada", a(URL + "/healthz/"), f"<code>{{\"status\": \"ok\", \"database\": \"ok\", \"revision\": \"{SHA}\"}}</code>"],
], "small")}
<div>
{img(ev("cd/d01_cd_run_9f1dab8.png"), "Figura 30. CD #1: disparado por workflow_run sobre 9f1dab8, éxito, con enlace al environment.")}
{img(ev("cd/d02_cd_log_hook_y_healthz.png"), "Figura 31. Log de CD: HTTP 200 del hook; los intentos 1–4 aún ven 8143530 y el 5 ve 9f1dab8 con la base ok.")}
</div>
<div>
{img(ev("cd/d03_render_evento_deploy_9f1dab8.png"), "Figura 32. Eventos de Render: el deploy de 9f1dab8 fue disparado por el deploy hook y quedó live.")}
{img(ev("cd/d04_healthz_sha_publicado.png"), "Figura 33. /healthz/ público: base ok y revisión 9f1dab8…, el mismo SHA aprobado por CI.")}
</div>
<h3>Caso fallido: rama de práctica rechazada por CI</h3>
<p><b>Qué hicimos.</b> En la rama <code>practica/ci-falla</code> introdujimos a propósito una regresión de seguridad: <code>ShoppingItemViewSet.get_queryset</code> pasó a devolver <code>ShoppingItem.objects.all()</code>, sin el filtro por dueño. Abrimos el {a(PR_FALLA, "PR #3")} hacia <code>main</code>.</p>
<p><b>Qué prueba falló.</b> En el {a(CI_FALLA, "run 49343688376")} (commit <code>b748451</code>), <code>P4SinPermisoTests.test_editar_producto_ajeno_responde_404_y_no_cambia</code> terminó con <code>AssertionError: 200 != 404</code>: con el cambio, <code>beto</code> podía editar un producto de <code>ana</code>, una falla de autorización a nivel de objeto (OWASP API1:2023). Las otras 68 pruebas pasaron. El check <code>tests</code> quedó en rojo y GitHub bloqueó el botón de fusión.</p>
<p><b>Cómo comprobamos que no se publicó.</b> El cambio nunca llegó a <code>main</code>, y CD solo se ejecuta tras un CI exitoso de un push a <code>main</code>. El historial de CD tiene una sola ejecución, la de <code>9f1dab8</code>. El PR indica «This branch has not been deployed» y <code>/healthz/</code> siguió devolviendo <code>9f1dab8</code>.</p>
<p><b>Cómo lo corregimos.</b> El commit <code>53915f2</code> restauró el filtro <code>ShoppingItem.objects.filter(shopping_list__user=self.request.user)</code>. El {a(CI_ARREGLO, "run 49344214555")} pasó las 69 pruebas y el check volvió a verde. Como la rama solo servía de práctica y su resultado neto era no cambiar nada, cerramos el PR <b>sin fusionarlo</b>.</p>
<div>
{img(ev("ci/c04_practica_pr_bloqueado.png"), "Figura 34. PR #3: «All checks have failed», el check obligatorio tests en rojo y la fusión bloqueada.")}
{img(ev("ci/c05_practica_ci_fallido_log.png"), "Figura 35. Log del CI fallido: FAIL en test_editar_producto_ajeno… (200 != 404), «FAILED (failures=1)».")}
</div>
{img(ev("ci/c06_practica_corregida_ci_verde.png"), "Figura 36. Mismo PR después de la corrección: b748451 ✗ y 53915f2 ✓. Cerrado sin fusionar; la rama nunca se desplegó.")}
{codigo(falla, "evidencia/cd/d05_practica_no_publicada.txt")}"""


def s7():
    return """
<h2>7. Uso de herramientas de IA</h2>
<p>Usamos <b>Claude Code</b> (Anthropic) como asistente durante todo el trabajo: propuso y escribió la primera versión de la API, las pruebas, el cliente, <code>build.sh</code> y los workflows; operó el navegador para capturar la evidencia y redactó el borrador de este informe. Nosotros definimos los casos, revisamos el código y las decisiones (por ejemplo, responder 404 y no 403 ante un recurso ajeno, CORS sin credenciales, Auto-Deploy en Off y el despliegue por SHA) y comprobamos que cada resultado corresponde a una ejecución real. Mostrar que las pruebas detectan la regresión de autorización fue parte de esa verificación. Las cuentas, contraseñas y claves son ficticias o se generaron para este proyecto, y ninguna aparece en el repositorio ni en las capturas.</p>"""


def s8():
    fuentes = [
        ("Render: deploy de Django", "https://render.com/docs/deploy-django"),
        ("Render: deploy hooks", "https://render.com/docs/deploy-hooks"),
        ("Render: variables de entorno", "https://render.com/docs/configure-environment-variables"),
        ("Render: variables por defecto (RENDER_GIT_COMMIT, RENDER_EXTERNAL_HOSTNAME)", "https://render.com/docs/environment-variables"),
        ("Render: health checks", "https://render.com/docs/health-checks"),
        ("Render: plan gratuito", "https://render.com/docs/free"),
        ("Neon: Django", "https://neon.com/docs/guides/django"),
        ("Neon: conexión segura", "https://neon.com/docs/connect/connect-securely"),
        ("Neon: planes", "https://neon.com/docs/introduction/plans"),
        ("GitHub Actions: eventos (workflow_run)", "https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows"),
        ("GitHub Actions: environments", "https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments"),
        ("GitHub Actions: secrets", "https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets"),
        ("GitHub Actions: variables", "https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables"),
        ("GitHub Actions: contenedor de PostgreSQL", "https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers"),
        ("GitHub Actions: uso seguro", "https://docs.github.com/en/actions/reference/security/secure-use"),
        ("GitHub: ramas protegidas", "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches"),
        ("Django: checklist de despliegue", "https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/"),
        ("Django: DATABASES", "https://docs.djangoproject.com/en/6.1/ref/settings/#databases"),
        ("DRF: autenticación", "https://www.django-rest-framework.org/api-guide/authentication/"),
        ("DRF: permisos", "https://www.django-rest-framework.org/api-guide/permissions/"),
        ("DRF: limitación de peticiones", "https://www.django-rest-framework.org/api-guide/throttling/"),
        ("django-cors-headers", "https://github.com/adamchainz/django-cors-headers"),
        ("MDN: CORS", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS"),
        ("OWASP API Security Top 10 2023: API1 BOLA", "https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/"),
    ]
    return f"""
<h2>8. Conclusiones</h2>
<p><b>Qué funcionó.</b> La cadena completa quedó verificada con ejecuciones reales. Un cambio entra a <code>main</code> solo por PR con el check <code>tests</code> en verde; CD publica exactamente ese SHA y no da el despliegue por terminado hasta que <code>/healthz/</code> confirma la revisión y la base. Un cambio defectuoso (la regresión de autorización) fue detenido por CI antes de llegar a <code>main</code> o a Render. En el navegador, la API acepta al origen autorizado, bloquea al no autorizado, rechaza al anónimo y aísla los datos de cada usuario. Los datos sobreviven a los redespliegues porque viven en Neon y no en la instancia.</p>
<p><b>Limitación detectada.</b> Los tokens de DRF (<code>rest_framework.authtoken</code>) no expiran y se guardan en texto plano en la base: si alguien lee la tabla <code>authtoken_token</code> o roba un token, puede usarlo hasta que el usuario cierre sesión. Hoy lo mitigan el logout que borra el token, el límite de intentos de login y que el cliente lo guarde solo en memoria.</p>
<p><b>Mejora que aplicaríamos.</b> Reemplazar esos tokens por tokens con expiración que se guarden como hash (por ejemplo django-rest-knox, o JWT de vida corta con renovación), y agregar a CI una prueba que verifique que un token vencido se rechaza. Otros pendientes menores: el arranque en frío del plan Free (cerca de 1 minuto) y que cada petición abre una conexión TLS nueva a Neon (<code>CONN_MAX_AGE = 0</code>).</p>
<h3>Referencias oficiales (consultadas el {FECHA})</h3>
{tabla(["Fuente", "Enlace"], [[n, a(u)] for n, u in fuentes], "xs")}
<h3>Anexos en el repositorio</h3>
{tabla(["Anexo", "Ruta"], [[n, a(f"{REPO}/tree/main/{r}", r)] for n, r in [
    ["API, permisos y /healthz/", "shopping/api.py"],
    ["Pruebas de la API", "shopping/test_api.py"],
    ["Workflows de CI y CD", ".github/workflows"],
    ["Build de Render", "build.sh"],
    ["Cliente web local", "evaluacion_u4/cliente"],
    ["Laboratorio local (orígenes 5500 y 5501)", "evaluacion_u4/herramientas"],
    ["Evidencia: local, ci, cd, render, neon", "evaluacion_u4/evidencia"],
    ["Instrucciones, endpoints y ajustes de Render", "evaluacion_u4/README.md"],
]], "small")}"""


CSS = """
@page { size: A4; margin: 15mm 14mm 16mm; @bottom-center { content: counter(page); font: 9pt Arial; color: #5C6B66; } }
body { font-family: 'Liberation Sans', Arial, sans-serif; font-size: 10pt; line-height: 1.42; color: #1B2B26; }
h1 { font-size: 24pt; color: #0F3D2E; margin: 6pt 0; }
h2 { font-size: 15pt; color: #0F3D2E; border-bottom: 2px solid #9CCBB4; padding-bottom: 3pt; margin: 18pt 0 8pt; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #1F7A5A; margin: 12pt 0 5pt; page-break-after: avoid; }
p { margin: 4pt 0 7pt; text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0 9pt; }
tr { page-break-inside: avoid; }
th { background: #0F3D2E; color: #fff; text-align: left; padding: 3.5pt 5pt; font-size: 9pt; }
td { border: 1px solid #D5E3DC; padding: 3pt 5pt; vertical-align: top; }
table.small td, table.small th { font-size: 8.6pt; }
table.xs td, table.xs th { font-size: 7.8pt; padding: 2.5pt 4pt; }
table.ficha td:first-child { font-weight: bold; width: 26%; background: #EEF5F1; }
table.ficha thead { display: none; }
code { font-family: 'Liberation Mono', monospace; font-size: 8.4pt; background: #F1F4F2; padding: 0 2pt; border-radius: 2pt; }
pre.code { font-family: 'Liberation Mono', monospace; font-size: 7.8pt; background: #F4F6F5; border: 1px solid #D5E3DC; border-radius: 4pt; padding: 6pt; white-space: pre-wrap; margin: 2pt 0 9pt; page-break-inside: avoid; }
.code-title { font-size: 8.5pt; font-weight: bold; color: #35607D; margin-top: 6pt; }
figure { margin: 6pt auto 10pt; text-align: center; page-break-inside: avoid; }
figure img { border: 1px solid #D5E3DC; max-height: 100mm; object-fit: contain; }
figcaption { font-size: 8.3pt; color: #5C6B66; margin-top: 3pt; text-align: left; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; align-items: start; }
.portada { height: 250mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always; }
.portada .kicker { color: #D9922E; font-weight: bold; letter-spacing: 1.5pt; text-transform: uppercase; font-size: 10pt; }
.portada .sub { font-size: 13pt; color: #5C6B66; margin-bottom: 18pt; }
"""


def main():
    cuerpo = portada() + s1() + s2() + s3() + s4() + s5() + s6() + s7() + s8()
    (AQUI / "informe.html").write_text(
        f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Informe Evaluación 4 - Desarrollo Seguro</title>'
        f'<style>{CSS}</style></head><body>{cuerpo}</body></html>')
    print("OK", AQUI / "informe.html")


if __name__ == "__main__":
    main()
