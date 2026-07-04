from django.db import models
from shop.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En traitement'),
        ('shipped', 'Expédiée'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('paid', 'Payée'),
        ('failed', 'Échouée'),
        ('refunded', 'Remboursée'),
    ]

    # Coordonnées client
    first_name = models.CharField('Prénom', max_length=100)
    last_name = models.CharField('Nom', max_length=100)
    email = models.EmailField('Email')
    phone = models.CharField('Téléphone', max_length=20, blank=True)

    # Adresse de livraison
    address = models.CharField('Adresse', max_length=250)
    postal_code = models.CharField('Code postal', max_length=20)
    city = models.CharField('Ville', max_length=100)
    country = models.CharField('Pays', max_length=100, default='France')

    # Statuts
    status = models.CharField(
        'Statut', max_length=20,
        choices=STATUS_CHOICES, default='pending'
    )
    payment_status = models.CharField(
        'Statut paiement', max_length=20,
        choices=PAYMENT_STATUS_CHOICES, default='pending'
    )

    # Métadonnées
    created = models.DateTimeField('Créée le', auto_now_add=True)
    updated = models.DateTimeField('Mise à jour', auto_now=True)

    # Champ de note
    note = models.TextField('Note client', blank=True)

    class Meta:
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'
        ordering = ['-created']

    def __str__(self):
        return f'Commande #{self.id} — {self.get_full_name()}'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE,
        related_name='items', verbose_name='Commande'
    )
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT,
        related_name='order_items', verbose_name='Produit'
    )
    price = models.DecimalField('Prix unitaire', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Quantité', default=1)

    class Meta:
        verbose_name = 'Ligne de commande'
        verbose_name_plural = 'Lignes de commande'

    def __str__(self):
        return f'{self.quantity}x {self.product.name}'

    def get_cost(self):
        return self.price * self.quantity

# Create your models here.
