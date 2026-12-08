
from django.urls import path

from .views import (
    users,
    otp
)

app_name = 'accounts'

urlpatterns = [
    path(
        'register/',
        users.UserRegisterView.as_view(),
        name='user_register'
    ),
    path(
        'login/',
        users.UserLoginView.as_view(),
        name='user_login'
    ),
    path(
        'verify/',
        otp.UserRegisterVerifyCodeView.as_view(),
        name='verify_code'
    ),
    path(
        'login/verify/',
        otp.UserLoginVerifyCodeView.as_view(),
        name='login_verify'
    ),
    path(
        'logout/',
        users.UserLogoutView.as_view(),
        name='user_logout'
    ),
]