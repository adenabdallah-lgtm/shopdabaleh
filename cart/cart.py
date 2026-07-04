from decimal import Decimal
from django.conf import settings
from shop.models import Product


class Cart:
    """
    Gestionnaire du panier basé sur les sessions Django.
    Chaque item stocke: product_id, quantity, price.
    """

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):
        """Ajoute un produit ou met à jour sa quantité."""
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.final_price),
            }
        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        # Limiter la quantité au stock disponible
        if self.cart[product_id]['quantity'] > product.stock:
            self.cart[product_id]['quantity'] = product.stock

        self.save()

    def remove(self, product):
        """Supprime un produit du panier."""
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        """Marque la session comme modifiée."""
        self.session.modified = True

    def __iter__(self):
        """Itère sur les items du panier en récupérant les produits depuis la BDD."""
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids).select_related('category')
        cart = self.cart.copy()

        for product in products:
            cart[str(product.id)]['product'] = product

        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        """Retourne le nombre total d'articles (somme des quantités)."""
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        """Calcule le montant total du panier."""
        return sum(
            Decimal(item['price']) * item['quantity']
            for item in self.cart.values()
        )

    def get_item_count(self):
        """Retourne le nombre de lignes distinctes dans le panier."""
        return len(self.cart)

    def clear(self):
        """Vide le panier de la session."""
        del self.session[settings.CART_SESSION_ID]
        self.save()