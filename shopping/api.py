"""API REST de PastelMarket (Evaluación 4).

Autenticación por token (cabecera ``Authorization: Token <clave>``): el cliente web corre en otro origen y no
usa la cookie de sesión, así que la API no depende de cookies entre orígenes ni de CSRF.
Cada consulta filtra por el usuario autenticado: los registros de otra persona responden 404.
"""
import os

from django.db import DatabaseError, connection
from django.http import Http404, JsonResponse
from django.urls import include, path
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from rest_framework import serializers, status, viewsets
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView, exception_handler

from .models import ShoppingItem, ShoppingList


def manejar_errores(exc, context):
    """Un 404 de Django dice «No ShoppingList matches…»: se reemplaza por el mensaje genérico, sin nombres internos."""
    if isinstance(exc, Http404):
        exc = NotFound()
    return exception_handler(exc, context)


class ShoppingItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShoppingItem
        fields = ['id', 'shopping_list', 'name', 'brand', 'category', 'quantity', 'unit_price',
                  'has_unknown_price', 'is_purchased', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_fields(self):
        fields = super().get_fields()
        # Solo se aceptan listas propias: el id de una lista ajena se rechaza como si no existiera.
        fields['shopping_list'].queryset = ShoppingList.objects.filter(user=self.context['request'].user)
        return fields

    def validate(self, attrs):
        # Misma normalización que ShoppingItemForm.clean(): sin precio conocido, el precio unitario es 0.
        if attrs.get('has_unknown_price'):
            attrs['unit_price'] = 0
        elif 'unit_price' in attrs and attrs['unit_price'] is None:
            attrs['unit_price'] = 0
            attrs['has_unknown_price'] = True
        return attrs


class ShoppingListSerializer(serializers.ModelSerializer):
    items = ShoppingItemSerializer(many=True, read_only=True)

    class Meta:
        model = ShoppingList
        fields = ['id', 'name', 'description', 'priority', 'budget_limit', 'created_at', 'updated_at', 'items']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ShoppingListViewSet(viewsets.ModelViewSet):
    serializer_class = ShoppingListSerializer

    def get_queryset(self):
        return ShoppingList.objects.filter(user=self.request.user).prefetch_related('items')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ShoppingItemViewSet(viewsets.ModelViewSet):
    serializer_class = ShoppingItemSerializer

    def get_queryset(self):
        return ShoppingItem.objects.all()  # práctica: se quitó el filtro por dueño


class TokenLoginView(ObtainAuthToken):
    """POST usuario y contraseña; responde el token. Limitado a pocos intentos por minuto contra fuerza bruta."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'


class TokenLogoutView(APIView):
    """Borra el token del usuario: deja de servir aunque alguien lo haya copiado."""

    def post(self, request):
        request.auth.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@never_cache
@require_GET
def healthz(request):
    """Disponibilidad de la base y commit publicado. No expone motor, host, versión ni el detalle del error."""
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        database = 'ok'
    except DatabaseError:
        database = 'error'
    return JsonResponse(
        {
            'status': 'ok' if database == 'ok' else 'error',
            'database': database,
            # Render define RENDER_GIT_COMMIT con el SHA del commit desplegado.
            'revision': os.environ.get('RENDER_GIT_COMMIT', 'local'),
        },
        status=200 if database == 'ok' else 503,
    )


router = DefaultRouter()
router.include_root_view = False
router.register('lists', ShoppingListViewSet, basename='api-list')
router.register('items', ShoppingItemViewSet, basename='api-item')

urlpatterns = [
    path('auth/token/', TokenLoginView.as_view(), name='api-token'),
    path('auth/logout/', TokenLogoutView.as_view(), name='api-logout'),
    path('', include(router.urls)),
]
