from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages

from ..models.otp import OtpCode
from ..models.users import User

from ..forms.otp import VerifyCodeForm


class UserRegisterVerifyCodeView(View):
    form_class = VerifyCodeForm
    def get(self, request):
       form = self.form_class()
       return render(request, 'accounts/verify.html', {'form': form}) 

    def post(self, request):
        user_session = request.session['user_registration_info']
        code_instance = OtpCode.objects.get(phone_number = user_session['phone_number'])
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            if cd['code'] == code_instance.code:
                User.objects.create_user(
                    user_session['phone_number'], 
                    user_session['email'],
                    user_session['full_name'], 
                    user_session['password']
                )
                code_instance.delete()
                messages.success(request, 'you registered', 'success')
                return redirect('home:home')
            else:
                messages.error(request, 'this is wrong', 'danger')
                return redirect('accounts:verify_code')

        return redirect('home:home')