from django.urls import path

from . import views


urlpatterns = [

    path(
        'carrito/',
        views.carrito,
        name='carrito'
    ),

    path(
        'carrito/agregar/<int:producto_id>/',
        views.agregar_carrito,
        name='agregar_carrito'
    ),

    path(
        'pedido/crear/',
        views.crear_pedido,
        name='crear_pedido'
    ),

    path(
        'pagar/<int:pedido_id>/',
        views.pagar,
        name='pagar'
    ),

    path(
        'pago/exitoso/',
        views.pago_exitoso,
        name='pago_exitoso'
    ),

    path(
        'pago/fallido/',
        views.pago_fallido,
        name='pago_fallido'
    ),

    path(
        'pago/pendiente/',
        views.pago_pendiente,
        name='pago_pendiente'
    ),

]