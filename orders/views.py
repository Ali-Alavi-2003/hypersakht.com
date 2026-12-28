from django.shortcuts import render, get_object_or_404, redirect
from django.views import View


from .cart import Cart
from products.models.products import Product
from .forms import CartAddForm

# Create your views here.


class CartView(View):
    def get(self, request, *args, **kwargs):
        cart = Cart(request)
        return render(request, 'orders/cart.html', {'cart': cart})


class CartAddView(View):
    def post(self, request, product_id, *args, **kwargs):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        form = CartAddForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            cart.add(product=product, quantity=cd['quantity'])
        return redirect('orders:cart-view')


class CartRemoveView(View):
    def post(self, request, product_id, *args, **kwargs):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        if str(product.id) in cart.cart:
            del cart.cart[str(product.id)]
            cart.save()
        return redirect('orders:cart-view')