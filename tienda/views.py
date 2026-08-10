from decimal import Decimal

import mercadopago

from django.conf import settings

from django.shortcuts import (
    render,
    get_object_or_404,
    redirect
)

from django.contrib import messages

from django.db import transaction

from .models import Producto, Pedido, DetallePedido


def carrito(request):

    carrito = request.session.get('carrito', {})

    productos = []
    total = Decimal('0.00')

    for producto_id, cantidad in carrito.items():

        producto = get_object_or_404(
            Producto,
            id=producto_id,
            activo=True
        )

        subtotal = producto.precio * cantidad

        productos.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal,
        })

        total += subtotal

    return render(
        request,
        'tienda/carrito.html',
        {
            'productos': productos,
            'total': total,
        }
    )


def agregar_carrito(request, producto_id):

    producto = get_object_or_404(
        Producto,
        id=producto_id,
        activo=True
    )

    carrito = request.session.get('carrito', {})

    producto_id = str(producto.id)

    if producto_id in carrito:

        if carrito[producto_id] < producto.stock:
            carrito[producto_id] += 1

    else:

        carrito[producto_id] = 1

    request.session['carrito'] = carrito
    request.session.modified = True

    return redirect('carrito')


def pagar(request, pedido_id):

    pedido = get_object_or_404(
        Pedido,
        id=pedido_id
    )

    # Comprobar que existe el Access Token
    if not settings.MERCADOPAGO_ACCESS_TOKEN:

        return render(
            request,
            'tienda/error_pago.html',
            {
                'error': (
                    'No se encontró '
                    'MERCADOPAGO_ACCESS_TOKEN. '
                    'Revisa tu archivo .env y settings.py.'
                )
            },
            status=500
        )

    # Crear conexión con Mercado Pago
    sdk = mercadopago.SDK(
        settings.MERCADOPAGO_ACCESS_TOKEN
    )

    items = []

    for detalle in pedido.detalles.all():

        items.append({
            'title': detalle.producto.nombre,
            'quantity': detalle.cantidad,
            'currency_id': 'COP',
            'unit_price': float(detalle.precio),
        })

    preference_data = {

        'items': items,

        'external_reference': str(
            pedido.id
        ),

        'back_urls': {

            'success': (
                'http://127.0.0.1:8000/'
                'pago/exitoso/'
            ),

            'failure': (
                'http://127.0.0.1:8000/'
                'pago/fallido/'
            ),

            'pending': (
                'http://127.0.0.1:8000/'
                'pago/pendiente/'
            ),
        },
    }

    # Crear preferencia
    preference_response = sdk.preference().create(
        preference_data
    )

    # Mostrar respuesta en la terminal
    print(
        "RESPUESTA MERCADO PAGO:"
    )

    print(
        preference_response
    )

    # Obtener response
    preference = preference_response.get(
        'response',
        {}
    )

    # Comprobar que Mercado Pago devolvió un ID
    if 'id' not in preference:

        return render(
            request,
            'tienda/error_pago.html',
            {
                'error': preference_response
            },
            status=500
        )

    # Guardar ID de Mercado Pago
    pedido.mercado_pago_id = preference['id']

    pedido.save(
        update_fields=[
            'mercado_pago_id'
        ]
    )

    # Comprobar URL de pago
    if 'init_point' not in preference:

        return render(
            request,
            'tienda/error_pago.html',
            {
                'error': preference_response
            },
            status=500
        )

    # Redirigir a Mercado Pago
    return redirect(
        preference['init_point']
    )



@transaction.atomic
def crear_pedido(request):

    carrito = request.session.get(
        'carrito',
        {}
    )

    if not carrito:

        messages.warning(
            request,
            'Tu carrito está vacío.'
        )

        return redirect('carrito')

    total = Decimal('0.00')

    productos_carrito = []

    for producto_id, cantidad in carrito.items():

        producto = get_object_or_404(
            Producto,
            id=producto_id,
            activo=True
        )

        if cantidad > producto.stock:

            messages.error(
                request,
                f'No hay suficiente stock de '
                f'{producto.nombre}.'
            )

            return redirect('carrito')

        subtotal = producto.precio * cantidad

        total += subtotal

        productos_carrito.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal,
        })

    pedido = Pedido.objects.create(
        total=total,
        estado='pendiente'
    )

    for item in productos_carrito:

        DetallePedido.objects.create(
            pedido=pedido,
            producto=item['producto'],
            cantidad=item['cantidad'],
            precio=item['producto'].precio,
            subtotal=item['subtotal']
        )

    return redirect(
        'pagar',
        pedido_id=pedido.id
    )


def pago_exitoso(request):

    return render(
        request,
        'tienda/pago_exitoso.html'
    )


def pago_fallido(request):

    return render(
        request,
        'tienda/pago_fallido.html'
    )


def pago_pendiente(request):

    return render(
        request,
        'tienda/pago_pendiente.html'
    )
