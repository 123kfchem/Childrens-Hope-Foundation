from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.urls import reverse
import re
from .models import Donor, AdminUser


def validate_password(password):
    """Validate password meets requirements"""
    errors = []
    
    if len(password) < 8:
        errors.append('Password must be at least 8 characters long')
    
    if not re.search(r'[a-z]', password):
        errors.append('Password must contain at least one lowercase letter')
    
    if not re.search(r'[A-Z]', password):
        errors.append('Password must contain at least one uppercase letter')
    
    if not re.search(r'[0-9]', password):
        errors.append('Password must contain at least one number')
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append('Password must contain at least one symbol (!@#$%^&*(),.?":{}|<>)')
    
    return errors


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
        
        # Validate required fields
        if not email or not email.strip():
            messages.error(request, 'Email is required')
            return render(request, 'accounts/signup.html')
        
        # Normalize email to lowercase for case-insensitive comparison
        email = email.strip().lower()
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match')
            return render(request, 'accounts/signup.html')
        
        # Validate password strength
        password_errors = validate_password(password1)
        if password_errors:
            for error in password_errors:
                messages.error(request, error)
            return render(request, 'accounts/signup.html')
        
        if Donor.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'accounts/signup.html')
        
        # Check if email already exists (case-insensitive)
        if Donor.objects.filter(email__iexact=email).exists():
            messages.error(request, 'This email address is already registered. Please use a different email or try logging in.')
            return render(request, 'accounts/signup.html')
        
        # Check if phone number already exists (only if provided)
        if phone_number and phone_number.strip():
            if Donor.objects.filter(phone_number=phone_number).exists():
                messages.error(request, 'Phone number already registered')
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
                AdminUser.objects.create(user=user, is_super_admin=user.is_superuser)  # type: ignore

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
    orphanage = None
    
    # Get orphanage if user is an orphanage user
    if hasattr(user, 'orphanage_profile'):
        orphanage = user.orphanage_profile.orphanage
    
    if request.method == 'POST':
        user.email = request.POST.get('email', user.email)
        user.address = request.POST.get('address', user.address)
        
        # Update user's personal profile picture (separate from orphanage image)
        uploaded_image = request.FILES.get('profile_picture')
        if uploaded_image:
            user.profile_picture = uploaded_image
        
        user.save()
        
        # Update orphanage image separately if user is an orphanage user
        if orphanage:
            orphanage_image = request.FILES.get('orphanage_image')
            if orphanage_image:
                orphanage.image = orphanage_image
                orphanage.save()
        
        messages.success(request, 'Profile updated successfully')
        return redirect('profile')
    
    return render(request, 'accounts/profile.html', {'user': user, 'orphanage': orphanage})
