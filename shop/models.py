from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField('Nom', max_length=200)
    slug = models.SlugField('Slug', max_length=200, unique=True)
    description = models.TextField('Description', blank=True)
    image = models.ImageField(
        'Image', upload_to='categories/', blank=True, null=True
    )
    icon = models.CharField(
        'Icône FontAwesome', max_length=50, default='fa-tag',
        help_text='Ex: fa-laptop, fa-tshirt, fa-book'
    )

    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:product_list_by_category', args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE,
        related_name='products', verbose_name='Catégorie'
    )
    name = models.CharField('Nom', max_length=200)
    slug = models.SlugField('Slug', max_length=200)
    image = models.ImageField(
        'Image principale', upload_to='products/', blank=True, null=True
    )
    description = models.TextField('Description')
    price = models.DecimalField('Prix', max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(
        'Prix promo', max_digits=10, decimal_places=2,
        blank=True, null=True
    )
    stock = models.PositiveIntegerField('Stock', default=0)
    available = models.BooleanField('Disponible', default=True)
    featured = models.BooleanField('En vedette', default=False)
    created = models.DateTimeField('Créé le', auto_now_add=True)
    updated = models.DateTimeField('Mis à jour', auto_now=True)

    class Meta:
        verbose_name = 'Produit'
        verbose_name_plural = 'Produits'
        ordering = ['-created']
        indexes = [
            models.Index(fields=['id', 'slug']),
            models.Index(fields=['name']),
            models.Index(fields=['-created']),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:product_detail', args=[self.id, self.slug])

    @property
    def final_price(self):
        """Retourne le prix effectif (promo ou normal)."""
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_percentage(self):
        """Calcule le pourcentage de réduction."""
        if self.discount_price and self.price > 0:
            return int((1 - self.discount_price / self.price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

# Create your models here.
