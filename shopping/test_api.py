"""Pruebas de la API REST (Evaluación 4). Cada clase corresponde a un caso de la guía (P1–P4) más CORS y /healthz/.

Usuarios: un anónimo y dos usuarios normales (ana y beto); ningún superusuario.
"""
from unittest import mock

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import DatabaseError
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import ShoppingItem, ShoppingList

CLIENTE = 'http://localhost:5500'
OTRO_ORIGEN = 'http://localhost:5501'


class ApiBase(TestCase):
    def setUp(self):
        cache.clear()  # el contador de intentos de login vive en la caché
        self.ana = User.objects.create_user('ana', password='clave-ficticia-ana-1')
        self.beto = User.objects.create_user('beto', password='clave-ficticia-beto-1')
        self.lista_ana = ShoppingList.objects.create(user=self.ana, name='Feria de Ana')
        self.item_ana = ShoppingItem.objects.create(shopping_list=self.lista_ana, name='Pan', quantity=2, unit_price=1200)
        self.lista_beto = ShoppingList.objects.create(user=self.beto, name='Despensa de Beto')

    def cliente_de(self, user):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=user).key}')
        return client


class P1OperacionesValidasTests(ApiBase):
    def test_login_entrega_token_y_permite_consultar_las_listas_propias(self):
        respuesta = APIClient().post('/api/auth/token/', {'username': 'ana', 'password': 'clave-ficticia-ana-1'}, format='json')
        self.assertEqual(respuesta.status_code, 200)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Token {respuesta.json()['token']}")

        listas = client.get('/api/lists/')

        self.assertEqual(listas.status_code, 200)
        self.assertEqual([l['name'] for l in listas.json()], ['Feria de Ana'])
        self.assertEqual(listas.json()[0]['items'][0]['name'], 'Pan')

    def test_crear_producto_en_lista_propia(self):
        respuesta = self.cliente_de(self.ana).post(
            '/api/items/', {'shopping_list': self.lista_ana.pk, 'name': 'Leche', 'quantity': 3, 'unit_price': 990}, format='json')

        self.assertEqual(respuesta.status_code, 201)
        self.assertTrue(ShoppingItem.objects.filter(shopping_list=self.lista_ana, name='Leche', quantity=3).exists())

    def test_crear_lista_queda_asignada_al_usuario_autenticado_aunque_envie_otro_dueno(self):
        respuesta = self.cliente_de(self.ana).post('/api/lists/', {'name': 'Asado', 'user': self.beto.pk}, format='json')

        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(ShoppingList.objects.get(pk=respuesta.json()['id']).user, self.ana)

    def test_logout_invalida_el_token(self):
        client = self.cliente_de(self.ana)
        self.assertEqual(client.post('/api/auth/logout/').status_code, 204)
        self.assertEqual(client.get('/api/lists/').status_code, 401)


class P1EntradaInvalidaTests(ApiBase):
    def assert_rechazo_sin_cambios(self, datos, campo):
        antes = ShoppingItem.objects.count()
        respuesta = self.cliente_de(self.ana).post('/api/items/', {'shopping_list': self.lista_ana.pk, **datos}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn(campo, respuesta.json())
        self.assertEqual(ShoppingItem.objects.count(), antes)

    def test_cantidad_cero_se_rechaza(self):
        self.assert_rechazo_sin_cambios({'name': 'Huevos', 'quantity': 0}, 'quantity')

    def test_cantidad_sobre_el_maximo_se_rechaza(self):
        self.assert_rechazo_sin_cambios({'name': 'Huevos', 'quantity': 1000}, 'quantity')

    def test_nombre_vacio_se_rechaza(self):
        self.assert_rechazo_sin_cambios({'name': '   ', 'quantity': 1}, 'name')

    def test_precio_negativo_se_rechaza(self):
        self.assert_rechazo_sin_cambios({'name': 'Arroz', 'quantity': 1, 'unit_price': -50}, 'unit_price')

    def test_edicion_invalida_no_modifica_el_producto(self):
        respuesta = self.cliente_de(self.ana).patch(f'/api/items/{self.item_ana.pk}/', {'quantity': 5000}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.item_ana.refresh_from_db()
        self.assertEqual(self.item_ana.quantity, 2)


class P3SinAutenticacionTests(ApiBase):
    def test_anonimo_no_puede_leer(self):
        respuesta = APIClient().get('/api/lists/')
        self.assertEqual(respuesta.status_code, 401)
        self.assertNotIn('Feria de Ana', respuesta.content.decode())

    def test_anonimo_no_puede_escribir(self):
        antes = ShoppingItem.objects.count()
        respuesta = APIClient().post('/api/items/', {'shopping_list': self.lista_ana.pk, 'name': 'X', 'quantity': 1}, format='json')
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(ShoppingItem.objects.count(), antes)

    def test_token_inventado_se_rechaza(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION='Token ' + 'f' * 40)
        self.assertEqual(client.get('/api/lists/').status_code, 401)

    def test_contrasena_incorrecta_no_entrega_token(self):
        respuesta = APIClient().post('/api/auth/token/', {'username': 'ana', 'password': 'incorrecta'}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertNotIn('token', respuesta.json())
        self.assertFalse(Token.objects.filter(user=self.ana).exists())

    def test_intentos_de_login_repetidos_se_limitan(self):
        datos = {'username': 'ana', 'password': 'incorrecta'}
        codigos = [APIClient().post('/api/auth/token/', datos, format='json').status_code for _ in range(6)]
        self.assertEqual(codigos[:5], [400] * 5)
        self.assertEqual(codigos[5], 429)


class P4SinPermisoTests(ApiBase):
    """Beto está autenticado, pero los registros de Ana son privados: cambiar el id no le da acceso."""

    def setUp(self):
        super().setUp()
        self.beto_client = self.cliente_de(self.beto)

    def test_no_ve_listas_ajenas_en_el_listado(self):
        nombres = [l['name'] for l in self.beto_client.get('/api/lists/').json()]
        self.assertEqual(nombres, ['Despensa de Beto'])

    def test_leer_lista_ajena_por_id_responde_404_sin_nombres_internos(self):
        respuesta = self.beto_client.get(f'/api/lists/{self.lista_ana.pk}/')
        self.assertEqual(respuesta.status_code, 404)
        self.assertNotIn('ShoppingList', respuesta.content.decode())

    def test_editar_producto_ajeno_responde_404_y_no_cambia(self):
        respuesta = self.beto_client.patch(f'/api/items/{self.item_ana.pk}/', {'name': 'Hackeado'}, format='json')
        self.assertEqual(respuesta.status_code, 404)
        self.item_ana.refresh_from_db()
        self.assertEqual(self.item_ana.name, 'Pan')

    def test_borrar_lista_ajena_responde_404_y_no_borra(self):
        self.assertEqual(self.beto_client.delete(f'/api/lists/{self.lista_ana.pk}/').status_code, 404)
        self.assertTrue(ShoppingList.objects.filter(pk=self.lista_ana.pk).exists())

    def test_agregar_producto_a_lista_ajena_se_rechaza(self):
        antes = self.lista_ana.items.count()
        respuesta = self.beto_client.post(
            '/api/items/', {'shopping_list': self.lista_ana.pk, 'name': 'Intruso', 'quantity': 1}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('shopping_list', respuesta.json())
        self.assertEqual(self.lista_ana.items.count(), antes)

    def test_mover_producto_propio_a_lista_ajena_se_rechaza(self):
        item_beto = ShoppingItem.objects.create(shopping_list=self.lista_beto, name='Té', quantity=1)
        respuesta = self.beto_client.patch(f'/api/items/{item_beto.pk}/', {'shopping_list': self.lista_ana.pk}, format='json')
        self.assertEqual(respuesta.status_code, 400)
        item_beto.refresh_from_db()
        self.assertEqual(item_beto.shopping_list, self.lista_beto)


@override_settings(CORS_ALLOWED_ORIGINS=[CLIENTE])
class P2CorsTests(ApiBase):
    def preflight(self, origen, ruta='/api/lists/'):
        return self.client.options(ruta, HTTP_ORIGIN=origen, HTTP_ACCESS_CONTROL_REQUEST_METHOD='GET',
                                   HTTP_ACCESS_CONTROL_REQUEST_HEADERS='authorization')

    def test_origen_autorizado_recibe_permiso(self):
        respuesta = self.preflight(CLIENTE)
        self.assertEqual(respuesta.headers.get('Access-Control-Allow-Origin'), CLIENTE)
        self.assertIn('authorization', respuesta.headers.get('Access-Control-Allow-Headers', ''))
        self.assertNotIn('Access-Control-Allow-Credentials', respuesta.headers)

    def test_origen_no_autorizado_no_recibe_cabeceras(self):
        self.assertNotIn('Access-Control-Allow-Origin', self.preflight(OTRO_ORIGEN).headers)

    def test_cors_no_se_aplica_fuera_de_la_api(self):
        self.assertNotIn('Access-Control-Allow-Origin', self.preflight(CLIENTE, ruta='/login/').headers)


class HealthzTests(TestCase):
    @mock.patch.dict('os.environ', {'RENDER_GIT_COMMIT': 'abc123'})
    def test_informa_base_disponible_y_revision(self):
        respuesta = self.client.get('/healthz/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {'status': 'ok', 'database': 'ok', 'revision': 'abc123'})
        self.assertIn('no-cache', respuesta.headers['Cache-Control'])

    def test_base_caida_responde_503_sin_detalles(self):
        with mock.patch('shopping.api.connection.cursor', side_effect=DatabaseError('host=secreto password=x')):
            respuesta = self.client.get('/healthz/')
        self.assertEqual(respuesta.status_code, 503)
        self.assertEqual(respuesta.json()['database'], 'error')
        self.assertNotIn('secreto', respuesta.content.decode())
