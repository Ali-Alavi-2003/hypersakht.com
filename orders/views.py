from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
import requests, json
from django.conf import settings
from django.contrib import messages

from .cart import Cart
from products.models.products import Product
from .forms import CartAddForm
from .models import Order, OrderItem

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
    def get(self, request, order_id, *args, **kwargs):
        order = get_object_or_404(Order, id=order_id)
        request.session['order_pay'] = {'order_id': order.id}
        return render(request, 'orders/order.html', {'order': order})
    


class OrderPayView(LoginRequiredMixin, View):
    def get(self, request, order_id, *args, **kwargs):
        order = get_object_or_404(Order, id=order_id)

        zp_req_headers = {
            'accept': 'application/json',
            'content-type': 'application/json'
        }
        zp_req_data = {
            "merchant_id": settings.ZP_MERCHANT_ID,
            "amount": int(order.get_total_cost()),
            "callback_url": request.build_absolute_uri('orders:order_verify'),
            "description": f"Payment for order {order.id} - {order.updated}",
            'metadata': {
                'mobile': request.user.phone_number,
                'email': request.user.email,
            }
        }

        zp_req = requests.post(settings.ZP_API_REQUEST, headers=zp_req_headers, data=json.dumps(zp_req_data))

        if zp_req.json()['data']['code'] == 100:
            zp_authority = zp_req.json()['data']['authority']
            zp_payment_url = f"https://payment.zarinpal.com/pg/StartPay/{zp_authority}"
            return redirect(zp_payment_url)
        else:
            messages.error(request, "Payment request failed. Please try again.")
            return redirect('home:home')



class OrderVerifyView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        order_id = request.session['order_pay']['order_id']
        order = get_object_or_404(Order, id=order_id)

        zp_authority = request.GET.get('Authority')
        zp_status = request.GET.get('Status')

        if zp_status == 'OK':
            order = get_object_or_404(Order, user=request.user, status='pending')
            zp_verify_headers = {
                'accept': 'application/json',
                'content-type': 'application/json'
            }
            zp_verify_data = {
                "merchant_id": settings.ZP_MERCHANT_ID,
                "amount": int(order.get_total_cost()),
                "authority": zp_authority
            }

            zp_verify_req = requests.post(settings.ZP_API_VERIFY, headers=zp_verify_headers, data=json.dumps(zp_verify_data))

            if zp_verify_req.json()['data']['code'] == 100 and len(zp_verify_req.json()['errors'] == 0):
                order.paid = True
                order.save()
                messages.success(request, "Payment successful. Thank you for your purchase!")
                return redirect('home:home')
            else:
                messages.error(request, "Payment verification failed. Please contact support.")
                return redirect('home:home')
        else:
            messages.error(request, "Payment was not successful. Please try again.")
            return redirect('home:home')