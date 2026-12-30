from django.shortcuts import render, get_object_or_404, redirect
from django.views import View

from ..cart import Cart
from products.models.products import Product
from ..forms import CartAddForm, CouponApplyForm
from ..models import Order, OrderItem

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


class OrderCreateView(View):
    def get(self, request, *args, **kwargs):
        cart_instance = Cart(request)
        if not cart_instance:
            return redirect('orders:cart-view')
        order = Order.objects.create(user=request.user)
        for item in cart_instance:
            OrderItem.objects.create(
                order=order, 
                product=item['product'], 
                quantity=item['quantity'], 
                price=item['price'],
            )
        cart_instance.clear()
        return redirect('orders:order_detail', order.id)

class OrderDetailView(View):

    form_class = CouponApplyForm

    def get(self, request, order_id, *args, **kwargs):
        order = get_object_or_404(Order, id=order_id)
        request.session['order_pay'] = {'order_id': order.id}
        return render(request, 'orders/order.html', {'order': order, 'form': self.form_class()})