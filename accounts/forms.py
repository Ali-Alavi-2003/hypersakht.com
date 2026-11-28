from django import forms
from .models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.contrib.auth.password_validation import validate_password


class UserCreationForm(forms.ModelForm):
    password1 = forms.CharField(label='password', widget= forms.PasswordInput)
    password2 = forms.CharField(label='confirm password', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('email', 'phone_number','full_name')


    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password1'] and cd['password2'] and cd['password1'] != cd['password2']:
            raise ValidationError('password dont match')
        return cd['password2']

    def save(self, commit = True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user

class UserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(
        help_text = 'you can change password using <a href=\"../password\>this form</a>.'
    )
    class Meta:
        model = User
        fields = ('email', 'phone_number', 'full_name', 'password', 'last_login')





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