from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Category, Product


def product_list(request, category_slug=None):
    """Liste des produits avec filtrage par catégorie et recherche."""
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category')

    # Filtrage par catégorie
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    # Recherche
    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    # Tri
    sort = request.GET.get('sort', '-created')
    valid_sorts = {
        'price_asc': 'price',
        'price_desc': '-price',
        'name': 'name',
        'newest': '-created',
    }
    sort_key = valid_sorts.get(sort, '-created')
    products = products.order_by(sort_key)

    context = {
        'category': category,
        'categories': categories,
        'products': products,
        'query': query,
        'sort': sort,
        'total_count': products.count(),
    }
    return render(request, 'shop/product_list.html', context)


def product_detail(request, id, slug):
    """Page de détail d'un produit."""
    product = get_object_or_404(
        Product, id=id, slug=slug, available=True
    )
    # Produits similaires (même catégorie, hors produit courant)
    related_products = Product.objects.filter(
        category=product.category, available=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop/product_detail.html', context)

# Create your views here.
