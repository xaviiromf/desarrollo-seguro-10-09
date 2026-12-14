'use strict';

const API = 'http://localhost:8000';
// El token vive solo en memoria: no queda en localStorage ni en cookies y se pierde al recargar.
let token = null;

const $ = (sel) => document.querySelector(sel);
$('#origen').textContent = location.origin;
$('#api').textContent = API;

function registrar(metodo, url, estado, detalle) {
  const li = document.createElement('li');
  li.textContent = `${new Date().toLocaleTimeString('es-CL')}  ${metodo} ${url} → ${estado}${detalle ? '  ' + detalle : ''}`;
  li.className = typeof estado === 'number' && estado < 400 ? 'ok' : 'error';
  $('#registro').prepend(li);
}

async function api(metodo, ruta, cuerpo) {
  const headers = { Accept: 'application/json' };
  if (cuerpo !== undefined) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = `Token ${token}`;
  let respuesta;
  try {
    respuesta = await fetch(API + ruta, { method: metodo, headers, body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo) });
  } catch {
    // Un bloqueo de CORS no entrega estado ni cuerpo a JavaScript: solo un TypeError. El detalle está en DevTools.
    registrar(metodo, API + ruta, 'bloqueada', '(sin respuesta legible: ver la consola de DevTools)');
    return { estado: 0, ok: false, datos: null };
  }
  const datos = respuesta.status === 204 ? null : await respuesta.json().catch(() => null);
  registrar(metodo, API + ruta, respuesta.status, respuesta.ok ? '' : JSON.stringify(datos));
  return { estado: respuesta.status, ok: respuesta.ok, datos };
}

function actualizarSesion(usuario) {
  $('#estado-sesion').textContent = token
    ? `Token obtenido para «${usuario}» (guardado solo en memoria).`
    : 'Sin token: las peticiones se envían como usuario anónimo.';
  $('#btn-logout').disabled = !token;
}

function pintarListas(listas) {
  const contenedor = $('#listas');
  contenedor.replaceChildren();
  for (const lista of listas) {
    const articulo = document.createElement('article');
    const titulo = document.createElement('h3');
    titulo.textContent = `#${lista.id} ${lista.name}`;
    const ul = document.createElement('ul');
    for (const item of lista.items) {
      const li = document.createElement('li');
      // textContent: un nombre con HTML se muestra como texto, nunca se ejecuta.
      li.textContent = `${item.name} × ${item.quantity}${item.is_purchased ? ' (comprado)' : ''}`;
      ul.append(li);
    }
    articulo.append(titulo, ul);
    contenedor.append(articulo);
  }
}

$('#form-login').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const form = new FormData(evento.target);
  const usuario = form.get('username');
  evento.target.elements.password.value = '';  // se borra antes de enviar, aunque la petición falle
  token = null;
  const r = await api('POST', '/api/auth/token/', { username: usuario, password: form.get('password') });
  token = r.ok ? r.datos.token : null;
  actualizarSesion(usuario);
});

$('#btn-logout').addEventListener('click', async () => {
  await api('POST', '/api/auth/logout/');
  token = null;
  actualizarSesion();
  $('#listas').replaceChildren();
});

$('#btn-listas').addEventListener('click', async () => {
  const r = await api('GET', '/api/lists/');
  pintarListas(r.ok ? r.datos : []);
});

$('#form-por-id').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const id = encodeURIComponent(evento.target.elements.lista.value);
  const r = await api('GET', `/api/lists/${id}/`);
  pintarListas(r.ok ? [r.datos] : []);
});

$('#form-item').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const f = evento.target.elements;
  const cuerpo = {
    shopping_list: Number(f.shopping_list.value),
    name: f.name.value,
    quantity: Number(f.quantity.value),
  };
  if (f.unit_price.value !== '') cuerpo.unit_price = Number(f.unit_price.value);
  const r = await api('POST', '/api/items/', cuerpo);
  if (r.ok) $('#btn-listas').click();
});
