from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.views.decorators.http import require_POST
from accounts.models import Donor
from django.contrib.auth import login
from .models import Orphanage, OrphanageUser, Need
from donations.models import Donation, Notification
from django.urls import reverse


def orphanage_list(request):
    """Display all approved orphanages"""
    orphanages = Orphanage.objects.filter(status='approved')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        orphanages = orphanages.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(address__icontains=search_query)
        )
    
    # Sort by
    sort_by = request.GET.get('sort', 'name')
    if sort_by == 'children':
        orphanages = orphanages.order_by('-total_children')
    elif sort_by == 'donations':
        orphanages = orphanages.annotate(
            donation_count=Count('needs__donations', filter=Q(needs__donations__status='completed'))
        ).order_by('-donation_count')
    else:
        orphanages = orphanages.order_by('name')
    
    return render(request, 'orphanages/list.html', {
        'orphanages': orphanages,
        'search_query': search_query
    })


def orphanage_detail(request, pk):
    """Display orphanage details"""
    orphanage = get_object_or_404(Orphanage, pk=pk)
    active_needs = orphanage.needs.filter(fulfilled=False).order_by('-priority')[:5]
    
    return render(request, 'orphanages/detail.html', {
        'orphanage': orphanage,
        'active_needs': active_needs
    })


def orphanage_signup(request):
    """Signup for orphanage managers using approved orphanage email."""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if not all([username, email, password1, password2]):
            messages.error(request, 'Please fill in all fields.')
            return render(request, 'orphanages/signup.html')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'orphanages/signup.html')

        orphanage = Orphanage.objects.filter(email=email, status='approved').first()
        if not orphanage:
            messages.error(request, 'No approved orphanage found for this email.')
            return render(request, 'orphanages/signup.html')

        if Donor.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'orphanages/signup.html')

        if Donor.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'orphanages/signup.html')

        user = Donor.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        OrphanageUser.objects.create(user=user, orphanage=orphanage, is_manager=True)

        messages.success(request, 'Account created! You can now log in.')
        login(request, user)
        return redirect('orphanage_dashboard')

    return render(request, 'orphanages/signup.html')


@login_required
def register_orphanage(request):
    """Allow an admin to register an orphanage (pending approval)."""
    # Only admins (staff or admin_profile) can register orphanages
    user = request.user
    if not (user.is_staff or hasattr(user, 'admin_profile')):
        messages.error(request, 'Only admins can register orphanages.')
        return redirect('home')

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        contact_person = request.POST.get('contact_person')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        registration_number = request.POST.get('registration_number')
        image = request.FILES.get('image')

        if not all([name, description, contact_person, email, phone, address, registration_number]):
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'orphanages/register.html')

        if Orphanage.objects.filter(registration_number=registration_number).exists():
            messages.error(request, 'An orphanage with this registration number already exists.')
            return render(request, 'orphanages/register.html')

        orphanage = Orphanage.objects.create(
            name=name,
            description=description,
            contact_person=contact_person,
            email=email,
            phone=phone,
            address=address,
            image=image,
            registration_number=registration_number,
            status='pending',
            created_by=request.user,
        )

        # Link the user as manager for the newly created orphanage
        OrphanageUser.objects.create(user=request.user, orphanage=orphanage, is_manager=True)

        # Notify admins about new registration
        from django.contrib.auth import get_user_model
        from donations.models import Notification
        AdminUserModel = get_user_model()
        admin_users = AdminUserModel.objects.filter(is_staff=True)
        for admin in admin_users:
            Notification.objects.create(
                user=admin,
                notification_type='donation_update',
                title='New orphanage registration pending approval',
                message=f'"{orphanage.name}" has been registered and awaits your review.',
                related_url=request.build_absolute_uri(reverse('approve_orphanage', args=[orphanage.pk]))
            )

        messages.success(request, 'Your orphanage has been submitted for approval. You will be notified once approved.')
        return redirect('home')

    return render(request, 'orphanages/register.html')


@login_required
def orphanage_dashboard(request):
    """Dashboard for orphanage managers"""
    if not hasattr(request.user, 'orphanage_profile'):
        messages.error(request, 'You are not authorized to access this page')
        return redirect('home')
    
    orphanage = request.user.orphanage_profile.orphanage
    if orphanage.status != 'approved':
        messages.warning(request, 'Your orphanage is not approved yet. Please wait for admin approval.')
        return redirect('home')
    needs = orphanage.needs.all().order_by('-created_at')
    donations = Donation.objects.filter(need__orphanage=orphanage).order_by('-created_at')[:10]
    
    stats = {
        'total_needs': needs.count(),
        'active_needs': needs.filter(fulfilled=False).count(),
        'fulfilled_needs': needs.filter(fulfilled=True).count(),
        'total_donations': Donation.objects.filter(need__orphanage=orphanage, status='completed').count(),
        'pending_donations': Donation.objects.filter(need__orphanage=orphanage, status='pending').count(),
    }
    
    return render(request, 'orphanages/dashboard.html', {
        'orphanage': orphanage,
        'needs': needs,
        'donations': donations,
        'stats': stats
    })


@login_required
def post_need(request):
    """Post a new need"""
    if not hasattr(request.user, 'orphanage_profile'):
        messages.error(request, 'You are not authorized to post needs')
        return redirect('home')
    
    orphanage = request.user.orphanage_profile.orphanage
    
    if request.method == 'POST':
        category = request.POST.get('category')
        title = request.POST.get('title')
        description = request.POST.get('description')
        quantity_needed = request.POST.get('quantity_needed')
        priority = request.POST.get('priority', 5)
        
        if not all([category, title, description, quantity_needed]):
            messages.error(request, 'Please fill in all required fields')
            return render(request, 'orphanages/post_need.html', {'orphanage': orphanage})
        
        need = Need.objects.create(
            orphanage=orphanage,
            category=category,
            title=title,
            description=description,
            quantity_needed=int(quantity_needed),
            priority=int(priority),
            posted_by=request.user
        )
        
        messages.success(request, f'Need "{need.title}" posted successfully!')
        return redirect('orphanage_dashboard')
    
    return render(request, 'orphanages/post_need.html', {'orphanage': orphanage})


@login_required
def edit_need(request, pk):
    """Edit an existing need"""
    need = get_object_or_404(Need, pk=pk)
    
    if not hasattr(request.user, 'orphanage_profile') or need.orphanage != request.user.orphanage_profile.orphanage:
        messages.error(request, 'You are not authorized to edit this need')
        return redirect('home')
    
    if request.method == 'POST':
        need.category = request.POST.get('category', need.category)
        need.title = request.POST.get('title', need.title)
        need.description = request.POST.get('description', need.description)
        need.quantity_needed = int(request.POST.get('quantity_needed', need.quantity_needed))
        need.priority = int(request.POST.get('priority', need.priority))
        need.save()
        
        messages.success(request, f'Need "{need.title}" updated successfully!')
        return redirect('orphanage_dashboard')
    
    return render(request, 'orphanages/edit_need.html', {'need': need})
