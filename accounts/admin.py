from django.contrib import admin
from .models import Student, User, Broadcast, ParentMessage, MessRecord

admin.site.register(Student)
admin.site.register(User)
admin.site.register(Broadcast)   # ✅ ADD THIS
admin.site.register(ParentMessage)
admin.site.register(MessRecord)