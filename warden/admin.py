from django.contrib import admin
from .models import WardenProfile

@admin.register(WardenProfile)
class WardenProfileAdmin(admin.ModelAdmin):
    list_display = ('warden_name', 'user')