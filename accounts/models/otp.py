from django.db import models


class OtpCode(models.Model):
    phone_number = models.CharField(max_length=11)
    code = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now_add=True)
    purpose = models.CharField(
    max_length=10,
    choices=[
        ('register', 'Registration'),
        ('login', 'Login'),
    ],
    default='register'
)


    def __str__(self):
        return f'{self.phone_number} - {self.code} - {self.created}'