from django.urls import path
from .views import orphanage_list, orphanage_detail, orphanage_dashboard, post_need, edit_need

urlpatterns = [
    path('', orphanage_list, name='orphanage_list'),
    path('<int:pk>/', orphanage_detail, name='orphanage_detail'),
    path('dashboard/', orphanage_dashboard, name='orphanage_dashboard'),
    path('post-need/', post_need, name='post_need'),
    path('edit-need/<int:pk>/', edit_need, name='edit_need'),
]

