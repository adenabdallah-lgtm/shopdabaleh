import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from shop.models import Product
from .cart import Cart


def cart_detail(request):
    """Page du panier."""
    cart = Cart(request)
    context = {'cart': cart}
    return render(request, 'cart/detail.html', context)


@require_POST
def cart_add(request, product_id):
    """Ajoute un article au panier (AJAX ou formulaire)."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)

    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
        override = data.get('override', False)
    except (json.JSONDecodeError, ValueError):
        quantity = int(request.POST.get('quantity', 1))
        override = request.POST.get('override', 'false') == 'true'

    quantity = max(1, min(quantity, product.stock))
    cart.add(product=product, quantity=quantity, override_quantity=override)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
       request.content_type == 'application/json':
        return JsonResponse({
            'success': True,
            'cart_count': len(cart),
            'cart_total': str(cart.get_total_price()),
            'message': f'"{product.name}" ajouté au panier.',
        })

    from django.shortcuts import redirect
    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, product_id):
    """Supprime un article du panier (AJAX)."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)

    return JsonResponse({
        'success': True,
        'cart_count': len(cart),
        'cart_total': str(cart.get_total_price()),
        'message': f'"{product.name}" retiré du panier.',
    })


@require_POST
def cart_update(request, product_id):
    """Met à jour la quantité d'un article (AJAX)."""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)

    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
    except (json.JSONDecodeError, ValueError):
        quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        cart.remove(product)
    else:
        quantity = min(quantity, product.stock)
        cart.add(product=product, quantity=quantity, override_quantity=True)

    # Recalcul de la ligne
    item_total = None
    for item in cart:
        if item['product'].id == product_id:
            item_total = str(item['total_price'])
            break

    return JsonResponse({
        'success': True,
        'cart_count': len(cart),
        'cart_total': str(cart.get_total_price()),
        'item_total': item_total,
        'quantity': quantity if quantity > 0 else 0,
    })

# Create your views here.
