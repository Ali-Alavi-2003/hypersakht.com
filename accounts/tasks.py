from celery import shared_task
from django.utils import timezone
from datetime import timedelta

from accounts.models.otp import OtpCode


@shared_task
def expired_otps():
    expire = timezone.now() - timedelta(minutes=2)

    delete_count, _ = OtpCode.objects.filter(created__lt=expire).delete()

    return delete_count