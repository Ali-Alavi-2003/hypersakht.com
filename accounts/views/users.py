from django.shortcuts import render, redirect
from django.views import View
import random
from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from django.contrib.auth import logout


from ..forms.otp import UserRegisterForm
from ..forms.users import UserLoginForm
from services.kavenegar import send_otp_code
from ..models.otp import OtpCode

# Create your views here.


class UserRegisterView(View):
    form_class = UserRegisterForm
    template_name = 'accounts/register.html'


    def get(self, request):
        form =self.form_class()
        return render(request, self.template_name, {'form': form})
    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            random_code = random.randint(1000, 9999)

            send_otp_code(
                phone_number=form.cleaned_data['phone'],
                code=random_code
            )
            OtpCode.objects.filter(
                phone_number=form.cleaned_data['phone'],
                purpose='register'
            ).delete()

            OtpCode.objects.create(
                phone_number=form.cleaned_data['phone'],
                code=random_code,
                purpose='register'
            )
            request.session['user_registration_info'] = {
                'phone_number': form.cleaned_data['phone'],
                'email': form.cleaned_data['email'],
                'full_name': form.cleaned_data['full_name'],
                'password': make_password(form.cleaned_data['password']),
            }
            messages.success(request, 'we sent you a code')
            return redirect('accounts:verify_code')

        return render(request, self.template_name, {'form':form})


class UserLoginView(View):
    form_class = UserLoginForm
    template_name = 'accounts/login.html'

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)

        if form.is_valid():
            phone = form.cleaned_data['phone']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                username=phone,
                password=password
            )

            if user is None:
                messages.error(
                    request,
                    'Phone number or password is incorrect.'
                )
                return render(
                    request,
                    self.template_name,
                    {'form': form}
                )

            random_code = random.randint(1000, 9999)

            try:
                send_otp_code(
                    phone_number=phone,
                    code=random_code
                )
            except Exception:
                messages.error(
                    request,
                    'Sending verification code failed. Please try again.'
                )
                return render(
                    request,
                    self.template_name,
                    {'form': form}
                )

            OtpCode.objects.filter(
                phone_number=phone,
                purpose='login'
            ).delete()

            OtpCode.objects.create(
                phone_number=phone,
                code=random_code,
                purpose='login'
            )

            request.session['pending_login_phone'] = phone

            messages.success(
                request,
                'Verification code sent successfully.'
            )

            return redirect('accounts:login_verify')

        return render(
            request,
            self.template_name,
            {'form': form}
        )



class UserLogoutView(View):

    def post(self, request):
        logout(request)
        return redirect('home:home')