from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from ..models.users import User
from accounts.models.otp import OtpCode


class UserRegisterForm(forms.Form):
    email = forms.EmailField()
    full_name = forms.CharField(label='full name')
    phone = forms.CharField(max_length=11)
    password = forms.CharField(widget=forms.PasswordInput)


    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError('This Email Exists...')
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if User.objects.filter(phone_number = phone).exists():
            raise ValidationError('This Phone is Exists...')
        if not phone.isdigit():
            raise ValidationError('Phone must contain only digits.')
        if len(phone) != 11:
            raise ValidationError('Please enter your successfully Phone')

        OtpCode.objects.filter(phone_number=phone).delete()
        return phone


    def clean_full_name(self):
        full_name = self.cleaned_data['full_name'].strip()
        if not full_name:
            raise ValidationError('Full name cannot be empty.')
        return full_name


    def clean_password(self):
        password = self.cleaned_data['password']
        validate_password(password)
        return password
    
    
class VerifyCodeForm(forms.Form):
    code = forms.IntegerField()