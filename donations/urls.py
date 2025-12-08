from django.urls import path
from .views import home, needs_list, need_detail, my_donations, update_donation_status
from .views import admin_dashboard, approve_orphanage, approve_donation, transparency_reports, view_report, download_report_pdf, chatbot_reply
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('', home, name='home'),
    path('needs/', needs_list, name='needs_list'),
    path('needs/<int:pk>/', need_detail, name='need_detail'),
    path('my-donations/', login_required(my_donations), name='my_donations'),
    path('update-donation/<int:pk>/', login_required(update_donation_status), name='update_donation'),
    path('admin/dashboard/', login_required(admin_dashboard), name='admin_dashboard'),
    path('admin/approve/<int:pk>/', login_required(approve_orphanage), name='approve_orphanage'),
    path('admin/approve-donation/<int:pk>/', login_required(approve_donation), name='approve_donation'),
    path('reports/', transparency_reports, name='transparency_reports'),
    path('reports/<int:pk>/', view_report, name='view_report'),
    path('reports/<int:pk>/download/', login_required(download_report_pdf), name='download_report_pdf'),
    path('api/chatbot/', chatbot_reply, name='chatbot_reply'),
]

