from django.urls import path

from .views import (
    users,
    otp
)

app_name = 'accounts'
urlpatterns = [
    path('register/', users.UserRegisterView.as_view(), name='user_register'),
    path('verify/', otp.UserRegisterVerifyCodeView.as_view(), name='verify_code')
]
