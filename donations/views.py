from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import date
from orphanages.models import Orphanage, Need
from .models import Donation, Notification, TransparencyReport
from accounts.models import Donor
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from decimal import Decimal
try:
    from reportlab.lib.pagesizes import letter, A4  # pyright: ignore[reportMissingModuleSource]
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # pyright: ignore[reportMissingModuleSource]
    from reportlab.lib.units import inch  # pyright: ignore[reportMissingModuleSource]
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image  # pyright: ignore[reportMissingModuleSource]
    from reportlab.lib import colors  # pyright: ignore[reportMissingModuleSource]
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY  # pyright: ignore[reportMissingModuleSource]
except ImportError:
    # Fallback for IDE type checking - reportlab is installed in venv
    pass
from io import BytesIO


PRESET_RESPONSES = {
    "how do i donate": "You can donate by choosing a need and selecting your donation type.",
    "how to donate": "Go to any need and click the donate button to support.",
    "how do i register": "Click the Sign Up button at the top-right corner to create your donor account.",
    "where do the donations go": "All donations go directly to the orphanages and needs listed on the platform.",
    "where do donations go": "All donations go directly to the orphanages and their listed needs.",
    "how to contact orphanage": "Each orphanage page has contact information provided by their staff.",
    "how to reset password": "Click 'Forgot Password' on the login page and follow the instructions to reset your password.",
    "how to volunteer": "Visit the orphanage profile and check for volunteer opportunities or contact their staff directly.",
    "how donations are verified": "Every donation is tracked and verified through our donation tracking system for transparency.",
    "how to view transparency reports": "You can view transparency reports by visiting the 'Transparency Reports' section from the menu.",
    "how to update my profile": "Go to your account settings by clicking on your profile picture, then select 'Edit Profile'.",
    "can i cancel a donation": "Once a donation is submitted, it cannot be canceled. Please contact support if you need assistance.",
    "how to contact support": "You can reach our support team via the 'Contact Us' page or by emailing hezekiahmonyancha60@gmail.org."
}


def _chatbot_response(message: str) -> str:
    """Return a canned reply based on fixed rules plus simple keyword logic."""
    text = message.lower()

    if 'admin' in text or 'dashboard' in text:
        return "Only verified staff members can access the admin dashboard."

    for key, reply in PRESET_RESPONSES.items():
        if key in text:
            return reply

    keyword_responses = [
        (
            ['donate', 'help', 'support'],
            "You can explore active needs on the Needs page and choose a cause "
            "to support. Once you pick a need, follow the instructions to pledge money "
            "or items. We appreciate your generosity!"
        ),
        (
            ['status', 'track', 'donation'],
            "To review your donations, open the My Donations section. Each entry "
            "shows its status (pending or completed) and you can upload proof when needed."
        ),
        (
            ['orphanage', 'partner'],
            "We partner with verified orphanages. New orphanages can apply through "
            "the platform and our admins review each submission for safety."
        ),
        (
            ['contact', 'question', 'support team'],
            "If you still have questions, please use the contact form or email "
            "our support team at support@childrenshome.org."
        ),
    ]

    for keywords, reply in keyword_responses:
        if any(keyword in text for keyword in keywords):
            return reply

    return (
        "Thanks for reaching out! You can browse needs, donate securely, and track "
        "your impact inside the dashboard. Let me know if you have a specific question."
    )


def home(request):
    """Home page with featured needs"""
    needs = Need.objects.filter(fulfilled=False).order_by('-priority', '-created_at')[:12]
    featured_orphanages = Orphanage.objects.filter(status='approved')[:6]
    
    return render(request, 'donations/home.html', {
        'needs': needs,
        'orphanages': featured_orphanages
    })

def chatbot_reply(request):
    """Return a simple chatbot reply (JSON) without external APIs."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    user_message = (request.POST.get('message') or '').strip()
    if not user_message:
        return JsonResponse({'error': 'Empty message'}, status=400)

    reply_text = _chatbot_response(user_message)
    return JsonResponse({'reply': reply_text})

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
        
        messages.success(
            request,
            f'Thank you for donating to {need.orphanage.name}! Your support makes a real difference.'
        )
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
    
    # Get pending donations (not approved by admin yet)
    pending_donations = donations.filter(admin_approved=False).order_by('-created_at')
    
    return render(request, 'admin/dashboard.html', {
        'stats': stats,
        'orphanages': orphanages[:10],
        'needs': needs[:10],
        'donations': donations[:10],
        'pending_donations': pending_donations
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
def approve_donation(request, pk):
    """Approve a donation made by a donor"""
    if not hasattr(request.user, 'admin_profile'):
        messages.error(request, 'You are not authorized to approve donations')
        return redirect('home')
    
    donation = get_object_or_404(Donation, pk=pk)
    
    if request.method == 'POST':
        donation.admin_approved = True
        donation.save()
        
        # Notify the donor about the approval
        Notification.objects.create(
            user=donation.donor,
            notification_type='donation_update',
            title='Donation Approved',
            message=f'Your donation to "{donation.need.title}" has been approved by the admin.',
            related_url=reverse('my_donations')
        )
        
        # Auto-generate impact report for the approved donation
        donation_date = donation.created_at.date()
        orphanage = donation.need.orphanage
        
        # Build items received description
        items_description = []
        if donation.donation_type == 'item':
            items_description.append(f"{donation.quantity} {donation.need.title}")
        elif donation.donation_type == 'money':
            items_description.append(f"Monetary donation of ${donation.amount}")
        elif donation.donation_type == 'service':
            items_description.append(f"Service/Volunteer donation")
        
        if donation.notes:
            items_description.append(f"Notes: {donation.notes}")
        
        # Create impact report
        report_title = f"Donation from {donation.donor.username} - {donation.need.title}"
        report_description = (
            f"Donation approved and received by {orphanage.name}. "
            f"Donor: {donation.donor.username} made a {donation.get_donation_type_display()} donation "
            f"on {donation_date.strftime('%B %d, %Y')}."
        )
        
        impact_description = (
            f"This donation from {donation.donor.username} will help support the children at {orphanage.name}. "
            f"The donation was made on {donation_date.strftime('%B %d, %Y')} and has been approved by the admin."
        )
        
        TransparencyReport.objects.create(
            orphanage=orphanage,
            donation=donation,
            title=report_title,
            description=report_description,
            report_period_start=donation_date,
            report_period_end=donation_date,
            total_donations_received=1,
            total_amount_received=donation.amount if donation.amount else Decimal('0'),
            items_received="\n".join(items_description),
            impact_description=impact_description
        )
        
        messages.success(request, f'Donation from {donation.donor.username} has been approved and impact report generated')
        return redirect('admin_dashboard')
    
    return redirect('admin_dashboard')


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


@login_required
def download_report_pdf(request, pk):
    """Generate and download PDF for a transparency report"""
    report = get_object_or_404(TransparencyReport, pk=pk)
    
    # Create a BytesIO buffer to receive PDF data
    buffer = BytesIO()
    
    # Create the PDF object
    doc = SimpleDocTemplate(buffer, pagesize=letter, 
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#FF6B6B'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#4ECDC4'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['Normal']
    normal_style.fontSize = 11
    normal_style.leading = 14
    
    # Title
    elements.append(Paragraph("Children's Hope Foundation", title_style(
        fontColor=colors.HexColor('#86A4A6'),
        parent=styles['Heading1']
    )))
    elements.append(Paragraph("Transparency Report", ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#95A5A6'),
        spaceAfter=30,
        alignment=TA_CENTER
    )))
    elements.append(Spacer(1, 0.2*inch))
    
    # Report Title
    elements.append(Paragraph(f"<b>{report.title}</b>", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Report Information
    info_data = [
        ['Orphanage:', report.orphanage.name],
    ]
    
    if report.donation:
        info_data.extend([
            ['Donor:', report.donation.donor.username],
            ['Donation Date:', report.donation.created_at.strftime('%B %d, %Y')],
            ['Donation Type:', report.donation.get_donation_type_display()],
        ])
        if report.donation.quantity:
            info_data.append(['Quantity:', str(report.donation.quantity)])
        if report.donation.amount:
            info_data.append(['Amount:', f"${report.donation.amount}"])
    
    info_data.extend([
        ['Report Period:', f"{report.report_period_start.strftime('%B %d, %Y')} - {report.report_period_end.strftime('%B %d, %Y')}"],
        ['Total Donations:', str(report.total_donations_received)],
    ])
    
    if report.total_amount_received:
        info_data.append(['Total Amount:', f"${report.total_amount_received}"])
    
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F8F9FA')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E0E0E0')),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Description
    if report.description:
        elements.append(Paragraph("<b>Description</b>", heading_style))
        elements.append(Paragraph(report.description, normal_style))
        elements.append(Spacer(1, 0.2*inch))
    
    # Items Received
    if report.items_received:
        elements.append(Paragraph("<b>Items Received</b>", heading_style))
        items_text = report.items_received.replace('\n', '<br/>')
        elements.append(Paragraph(items_text, normal_style))
        elements.append(Spacer(1, 0.2*inch))
    
    # Impact Description
    if report.impact_description:
        elements.append(Paragraph("<b>Impact Description</b>", heading_style))
        impact_text = report.impact_description.replace('\n', '<br/>')
        elements.append(Paragraph(impact_text, normal_style))
        elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(
        f"<i>Report generated on {timezone.now().strftime('%B %d, %Y at %I:%M %p')}</i>",
        ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#95A5A6'),
            alignment=TA_CENTER
        )
    ))
    
    # Build PDF
    doc.build(elements)
    
    # Get the value of the BytesIO buffer and write it to the response
    pdf = buffer.getvalue()
    buffer.close()
    
    # Create HTTP response with PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="transparency_report_{report.pk}_{report.orphanage.name.replace(" ", "_")}.pdf"'
    response.write(pdf)
    
    return response
