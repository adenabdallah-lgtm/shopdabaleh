from django.shortcuts import render
from shop.models import Product, Category


def home(request):
    """Page d'accueil avec produits en vedette et carousel."""
    featured_products = Product.objects.filter(
        available=True, featured=True
    ).select_related('category')[:8]

    new_arrivals = Product.objects.filter(
        available=True
    ).order_by('-created')[:4]

    categories = Category.objects.all()[:6]

    context = {
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'categories': categories,
    }
    return render(request, 'core/home.html', context)

# Create your views here.
