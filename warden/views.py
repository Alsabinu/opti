from django.shortcuts import render, redirect
from .models import WardenProfile

def warden_dashboard(request):
    try:
        warden = WardenProfile.objects.get(user=request.user)
    except WardenProfile.DoesNotExist:
        return redirect('login')   # or show an error page

    return render(request, 'warden_dashboard.html', {
        'warden_name': warden.warden_name
    })