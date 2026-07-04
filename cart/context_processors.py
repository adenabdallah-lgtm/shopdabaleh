from .cart import Cart


def cart(request):
    """Rend le panier disponible dans tous les templates."""
    return {'cart': Cart(request)}
def cart(request):
    cart = request.session.get('cart', {})
    return {'cart': cart}