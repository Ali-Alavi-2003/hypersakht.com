from django import forms
from ..models.users import User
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
        help_text = 'you can change password using <a href="../password">this form</a>.'
    )
    class Meta:
        model = User
        fields = ('email', 'phone_number', 'full_name', 'password', 'last_login')


class UserLoginForm(forms.Form):
    phone = forms.CharField(
        max_length=11,
        label='Phone Number'
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label='Password'
    )

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()

        if not phone.isdigit():
            raise ValidationError(
                'Phone must contain only digits.'
            )

        if len(phone) != 11:
            raise ValidationError(
                'Phone number must contain 11 digits.'
            )

        return phone