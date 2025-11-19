from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.urls import reverse
from .models import Donor, AdminUser


def donor_signup(request):
    """Handle donor registration"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match')
            return render(request, 'accounts/signup.html')
        
        if Donor.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'accounts/signup.html')
        
        if Donor.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'accounts/signup.html')
        
        user = Donor.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            address=address
        )
        messages.success(request, 'Account created successfully! You can now login.')
        return redirect('login')
    
    return render(request, 'accounts/signup.html')


def donor_login(request):
    """Handle donor login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')

            # Ensure staff/superusers have an AdminUser profile
            if (user.is_staff or user.is_superuser) and not hasattr(user, 'admin_profile'):
                AdminUser.objects.create(user=user, is_super_admin=user.is_superuser)

            # Redirect based on user type
            if hasattr(user, 'orphanage_profile'):
                orphanage = user.orphanage_profile.orphanage
                if orphanage.status != 'approved':
                    messages.warning(request, 'Your orphanage is not approved yet. You will be notified once approved.')
                    return redirect('home')
                return redirect('orphanage_dashboard')
            elif user.is_staff or hasattr(user, 'admin_profile'):
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'accounts/login.html')


@login_required
def donor_logout(request):
    """Handle logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('login')


@login_required
def profile(request):
    """View and edit user profile"""
    user = request.user
    
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.address = request.POST.get('address', user.address)
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully')
        return redirect('profile')
    
    return render(request, 'accounts/profile.html', {'user': user})
