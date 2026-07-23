from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"user": request.user})


@login_required
def user_list(request):
    from .models import User
    users = User.objects.all()
    return render(request, "accounts/user_list.html", {"users": users})
