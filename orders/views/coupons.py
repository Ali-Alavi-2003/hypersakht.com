from django.views import View
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
import datetime
from django.contrib import messages


from ..models import Coupon, Order
from ..forms import CouponApplyForm


class CouponApplyView(LoginRequiredMixin, View):
    form_class = CouponApplyForm

    def post(self, request, order_id, *args, **kwargs):
        now = datetime.datetime.now()
    
        # Get the order
        order = get_object_or_404(Order, id=order_id)
    
        form = self.form_class(request.POST)
    
        if form.is_valid():
            coupon_code = form.cleaned_data['code']
    
            try:
                coupon = Coupon.objects.get(
                    code__exact=coupon_code,
                    valid_from__lte=now,
                    valid_to__gte=now,
                    active=True
                )
    
            except Coupon.DoesNotExist:
                messages.error(
                    request,
                    "This coupon does not exist or is not valid."
                )
                return render(
                    request,
                    'orders/order.html',
                    {'order': order, 'form': form}
                )
    
            # Apply the coupon to the order
            order.coupon_code = coupon_code
            order.discount = coupon.discount
            order.save()
    
            messages.success(request, "Coupon applied successfully.")
    
            return redirect('orders:order_detail', order_id)
    
        return render(
            request,
            'orders/order.html',
            {'order': order, 'form': form}
        )