from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from orphanages.models import Orphanage, Need
from .models import Donation, Notification, TransparencyReport
from accounts.models import Donor
from django.urls import reverse
from django.http import JsonResponse
import os

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None


def home(request):
    """Home page with featured needs"""
    needs = Need.objects.filter(fulfilled=False).order_by('-priority', '-created_at')[:12]
    featured_orphanages = Orphanage.objects.filter(status='approved')[:6]
    
    return render(request, 'donations/home.html', {
        'needs': needs,
        'orphanages': featured_orphanages
    })

def chatbot_reply(request):
    """Proxy user message to OpenAI and return a reply (JSON)."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    user_message = (request.POST.get('message') or '').strip()
    if not user_message:
        return JsonResponse({'error': 'Empty message'}, status=400)

    api_key = os.environ.get('OPENAI_API_KEY')
    if OpenAI is None or not api_key:
        return JsonResponse({'reply': "The assistant isn't configured. Set OPENAI_API_KEY."})

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model='gpt-4o-mini',
            messages=[
                {'role': 'system', 'content': 'You are a concise, friendly assistant for a charity donation site.'},
                {'role': 'user', 'content': user_message},
            ],
            temperature=0.6,
            max_tokens=300,
        )
        reply_content = response.choices[0].message.content if getattr(response, 'choices', None) else ''
        reply_text = (reply_content or '').strip() or 'Sorry, I could not generate a response.'
        return JsonResponse({'reply': reply_text})
    except Exception:
        return JsonResponse({'reply': 'Sorry, something went wrong while contacting the assistant.'})

@login_required
def needs_list(request):
    """List all active needs"""
    needs = Need.objects.filter(fulfilled=False).select_related('orphanage').order_by('-priority', '-created_at')
    
    # Filter by category
    category = request.GET.get('category')
    if category:
        needs = needs.filter(category=category)
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        needs = needs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    return render(request, 'donations/needs_list.html', {
        'needs': needs,
        'selected_category': category,
        'search_query': search_query
    })


@login_required
def need_detail(request, pk):
    """View details of a specific need and make donation"""
    need = get_object_or_404(Need, pk=pk)
    donations = Donation.objects.filter(need=need, status='completed')[:10]
    
    # Check if user has already donated to this need
    user_donation = Donation.objects.filter(
        need=need,
        donor=request.user
    ).first()
    
    if request.method == 'POST':
        donation_type = request.POST.get('donation_type')
        quantity = int(request.POST.get('quantity', 1))
        amount = request.POST.get('amount')
        notes = request.POST.get('notes')
        
        if donation_type == 'money' and not amount:
            messages.error(request, 'Please specify donation amount')
            return render(request, 'donations/need_detail.html', {'need': need, 'donations': donations})
        
        donation = Donation.objects.create(
            donor=request.user,
            need=need,
            donation_type=donation_type,
            quantity=quantity,
            amount=float(amount) if amount else None,
            notes=notes,
            status='pending'
        )
        
        # Create notification for the orphanage
        Notification.objects.create(
            user=need.orphanage.staff.first().user if need.orphanage.staff.exists() else None,
            notification_type='donation_received',
            title=f'New Donation from {request.user.username}',
            message=f'{request.user.username} has donated to "{need.title}"',
            related_url=reverse('orphanage_dashboard')
        )
        
        messages.success(request, f'Donation submitted successfully! Thank you for your generosity.')
        return redirect('my_donations')
    
    return render(request, 'donations/need_detail.html', {
        'need': need,
        'donations': donations,
        'user_donation': user_donation
    })


@login_required
def my_donations(request):
    """View user's donations"""
    donations = Donation.objects.filter(donor=request.user).order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        donations = donations.filter(status=status)
    
    return render(request, 'donations/my_donations.html', {'donations': donations})


@login_required
def update_donation_status(request, pk):
    """Update donation status (mark as completed)"""
    donation = get_object_or_404(Donation, pk=pk)
    
    if donation.donor != request.user:
        messages.error(request, 'You are not authorized to update this donation')
        return redirect('my_donations')
    
    if request.method == 'POST':
        status = request.POST.get('status')
        proof_image = request.FILES.get('proof_image')
        
        donation.status = status
        
        if proof_image:
            donation.proof_image = proof_image
        
        donation.save()
        
        messages.success(request, 'Donation status updated successfully')
        return redirect('my_donations')
    
    return render(request, 'donations/update_donation.html', {'donation': donation})


@login_required
def admin_dashboard(request):
    """Admin dashboard with analytics"""
    # Check if user is admin
    if not hasattr(request.user, 'admin_profile'):
        messages.error(request, 'You are not authorized to access this page')
        return redirect('home')
    
    orphanages = Orphanage.objects.all()
    needs = Need.objects.all()
    donations = Donation.objects.all()
    
    stats = {
        'total_users': Donor.objects.count(),
        'total_orphanages': orphanages.count(),
        'pending_orphanages': orphanages.filter(status='pending').count(),
        'approved_orphanages': orphanages.filter(status='approved').count(),
        'total_needs': needs.count(),
        'active_needs': needs.filter(fulfilled=False).count(),
        'fulfilled_needs': needs.filter(fulfilled=True).count(),
        'total_donations': donations.count(),
        'completed_donations': donations.filter(status='completed').count(),
    }
    
    return render(request, 'admin/dashboard.html', {
        'stats': stats,
        'orphanages': orphanages[:10],
        'needs': needs[:10],
        'donations': donations[:10]
    })


@login_required
def approve_orphanage(request, pk):
    """Approve or reject an orphanage"""
    if not hasattr(request.user, 'admin_profile'):
        messages.error(request, 'You are not authorized')
        return redirect('home')
    
    orphanage = get_object_or_404(Orphanage, pk=pk)
    
    if request.method == 'POST':
        status = request.POST.get('status')  # 'approved' or 'rejected'
        orphanage.status = status
        orphanage.save()
        
        # Notify the creator about the decision
        if orphanage.created_by:
            note_title = 'Orphanage approved' if status == 'approved' else 'Orphanage rejected'
            note_msg = (
                f'Your orphanage "{orphanage.name}" has been approved and you can now access the dashboard.'
                if status == 'approved'
                else f'Your orphanage "{orphanage.name}" has been rejected.'
            )
            Notification.objects.create(
                user=orphanage.created_by,
                notification_type='orphanage_approved',
                title=note_title,
                message=note_msg,
                related_url=reverse('orphanage_dashboard') if status == 'approved' else ''
            )

        messages.success(request, f'Orphanage "{orphanage.name}" {status}')
        return redirect('admin_dashboard')
    
    return render(request, 'admin/approve_orphanage.html', {'orphanage': orphanage})


@login_required
def transparency_reports(request):
    """View transparency reports"""
    reports = TransparencyReport.objects.all().order_by('-created_at')
    return render(request, 'donations/reports.html', {'reports': reports})


@login_required
def view_report(request, pk):
    """View a specific transparency report"""
    report = get_object_or_404(TransparencyReport, pk=pk)
    return render(request, 'donations/report_detail.html', {'report': report})
