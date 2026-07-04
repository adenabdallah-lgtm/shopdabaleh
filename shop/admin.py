from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'product_count']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

    def product_count(self, obj):
        count = obj.products.count()
        return format_html(
            '<span style="color: #2563eb; font-weight: bold;">{}</span>', count
        )
    product_count.short_description = 'Nb. Produits'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category', 'price', 'discount_price',
        'stock', 'available', 'featured', 'thumbnail_preview', 'created'
    ]
    list_filter = ['available', 'featured', 'category', 'created']
    list_editable = ['price', 'stock', 'available', 'featured']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']
    date_hierarchy = 'created'
    ordering = ['-created']
    readonly_fields = ['thumbnail_preview', 'created', 'updated']

    fieldsets = (
        ('Informations générales', {
            'fields': ('category', 'name', 'slug', 'description')
        }),
        ('Tarification', {
            'fields': ('price', 'discount_price'),
            'classes': ('wide',)
        }),
        ('Inventaire & Statut', {
            'fields': ('stock', 'available', 'featured')
        }),
        ('Médias', {
            'fields': ('image', 'thumbnail_preview'),
        }),
        ('Métadonnées', {
            'fields': ('created', 'updated'),
            'classes': ('collapse',)
        }),
    )

    def thumbnail_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:60px; border-radius:4px;" />',
                obj.image.url
            )
        return format_html('<span style="color:#999;">Aucune image</span>')
    thumbnail_preview.short_description = 'Aperçu'

# Register your models here.
