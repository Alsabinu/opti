from django.conf import settings
from django.db import models

class WardenProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    warden_name = models.CharField(max_length=100)

    def __str__(self):
        return self.warden_name