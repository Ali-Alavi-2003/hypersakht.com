from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
import requests, json
from django.conf import settings
from django.contrib import messages

from ..models import Order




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