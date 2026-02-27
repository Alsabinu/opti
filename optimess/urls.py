from django.contrib import admin
from django.urls import path
from accounts import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('student/', views.student_dashboard, name='student_dashboard'),
    path('warden/', views.warden_dashboard, name='warden_dashboard'),
    path('warden/leave/', views.warden_leave, name='warden_leave'),
    path('warden/attendance/', views.warden_attendance, name='warden_attendance'),
    path('warden/broadcast/', views.warden_broadcast, name='warden_broadcast'),
    path('warden/mess/', views.warden_mess, name='warden_mess'),
    path('warden/parent/', views.warden_parent, name='warden_parent'),
    path('attendance/', views.student_attendance, name='student_attendance'),
    path('mess/', views.mess_dashboard, name='mess_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]