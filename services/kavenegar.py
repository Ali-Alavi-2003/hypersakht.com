from django.conf import settings
from kavenegar import KavenegarAPI


def send_otp_code(phone_number, code):
    if not settings.KAVENEGAR_API_KEY:
        raise ValueError("Kavenegar API Key is not configured")

    if not settings.KAVENEGAR_OTP_TEMPLATE:
        raise ValueError("Kavenegar OTP Template is not configured")

    api = KavenegarAPI(settings.KAVENEGAR_API_KEY)

    params = {
        "receptor": phone_number,
        "template": settings.KAVENEGAR_OTP_TEMPLATE,
        "token": str(code),
        "type": "sms",
    }

    response = api.verify_lookup(params)

    return response