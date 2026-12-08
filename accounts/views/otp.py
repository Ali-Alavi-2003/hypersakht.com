from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import login

from ..models.otp import OtpCode
from ..models.users import User

from ..forms.otp import VerifyCodeForm


class UserRegisterVerifyCodeView(View):
    form_class = VerifyCodeForm
    def get(self, request):
       form = self.form_class()
       return render(request, 'accounts/verify.html', {'form': form}) 

    def post(self, request):
        user_session = request.session.get('user_registration_info')

        if not user_session:
            messages.error(request, 'Registeration session expired.', 'danger')
            return redirect('home:home')

        code_instance = (
            OtpCode.objects.filter(
            phone_number=user_session['phone_number'],
            purpose='register'
        ).order_by('-created').first()
        )

        if not code_instance:
            messages.error(request, 'OTP code not found. Register again.', 'danger')
            return redirect('home:home')

        form = self.form_class(request.POST)

        if form.is_valid():
            cd = form.cleaned_data

            if timezone.now() >= code_instance.created + timedelta(minutes=2):
                code_instance.delete()
                request.session.pop('user_registration_info', None)
                messages.error(request, 'OTP code has expired. Register again.', 'danger')
                return redirect('home:home')

            if cd['code'] == code_instance.code:
                user = User(
                phone_number=user_session['phone_number'],
                email=user_session['email'],
                full_name=user_session['full_name'],
                password=user_session['password']
            )
                user.save()
                
                code_instance.delete()
                request.session.pop('user_registration_info', None)

                messages.success(request, 'you registered', 'success')
                return redirect('accounts:login_verify')
            
            messages.error(request, 'this is wrong', 'danger')
            return redirect('accounts:user_login')

        return render(
            request,
            'accounts/verify.html',
            {'form': form}
        )



class UserLoginVerifyCodeView(View):
    form_class = VerifyCodeForm
    template_name = 'accounts/login_verify.html'

    def get(self, request):
        if not request.session.get('pending_login_phone'):
            messages.error(request, 'Login session expired. Please login again.', 'danger')
            return redirect('accounts:user_login')

        form = self.form_class()

        return render(
            request,
            self.template_name,
            {'form': form}
        )

    def post(self, request):
        phone = request.session.get('pending_login_phone')

        if not phone:
            messages.error(request, 'Login session expired. Please login again.', 'danger')
            return redirect('accounts:user_login')

        form = self.form_class(request.POST)

        if form.is_valid():
            code_instance = OtpCode.objects.filter(
                phone_number=phone,
                purpose='login'
            ).order_by('-created').first()

            if not code_instance:
                messages.error(request, 'Verification code not found. Please login again.', 'danger')
                request.session.pop('pending_login_phone', None)
                return redirect('accounts:user_login')

            if timezone.now() >= code_instance.created + timedelta(minutes=2):
                code_instance.delete()
                request.session.pop('pending_login_phone', None)

                messages.error(request, 'Verification code expired. Please login again.', 'danger')
                return redirect('accounts:user_login')

            if form.cleaned_data['code'] != code_instance.code:
                messages.error(request, 'Verification code is incorrect.')
                return render(
                    request,
                    self.template_name,
                    {'form': form}
                )

            try:
                user = User.objects.get(
                    phone_number=phone,
                    is_active=True
                )
            except User.DoesNotExist:
                code_instance.delete()
                request.session.pop('pending_login_phone', None)

                messages.error(request, 'User not found. Please login again.')
                return redirect('accounts:user_login')

            code_instance.delete()
            request.session.pop('pending_login_phone', None)

            login(request, user)

            messages.success(request, 'You logged in successfully.')

            return redirect('home:home')

        return render(
            request,
            self.template_name,
            {'form': form}
        )
