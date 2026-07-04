from django.shortcuts import render, redirect, get_object_or_404
from cart.cart import Cart
from .models import Order, OrderItem
from .forms import OrderCreateForm, PaymentSimulationForm


def order_create(request):
    """Étape 1 : Formulaire de livraison."""
    cart = Cart(request)

    if len(cart) == 0:
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.payment_status = 'pending'
            order.save()

            # Création des lignes de commande
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity'],
                )

            # Mise à jour du stock
            for item in cart:
                product = item['product']
                product.stock -= item['quantity']
                product.save(update_fields=['stock'])

            # Stockage de l'ID en session pour l'étape paiement
            request.session['order_id'] = order.id
            return redirect('orders:order_payment')
    else:
        form = OrderCreateForm()

    context = {
        'cart': cart,
        'form': form,
        'step': 1,
    }
    return render(request, 'orders/checkout.html', context)


def order_payment(request):
    """Étape 2 : Simulation du paiement."""
    order_id = request.session.get('order_id')
    if not order_id:
        return redirect('cart:cart_detail')

    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        form = PaymentSimulationForm(request.POST)
        if form.is_valid():
            # Simulation : paiement toujours accepté
            order.payment_status = 'paid'
            order.status = 'processing'
            order.save()

            # Vider le panier
            cart = Cart(request)
            cart.clear()

            # Supprimer l'ID de session
            del request.session['order_id']

            return redirect('orders:order_confirmation', order_id=order.id)
    else:
        form = PaymentSimulationForm()

    context = {
        'order': order,
        'form': form,
        'step': 2,
    }
    return render(request, 'orders/payment.html', context)


def order_confirmation(request, order_id):
    """Étape 3 : Confirmation de commande."""
    order = get_object_or_404(Order, id=order_id, payment_status='paid')

    context = {
        'order': order,
        'step': 3,
    }
    return render(request, 'orders/confirmation.html', context)

# Create your views here.
