from django.urls import path
from .views import donor_signup, donor_login, donor_logout, profile

urlpatterns = [
    path('signup/', donor_signup, name='signup'),
    path('login/', donor_login, name='login'),
    path('logout/', donor_logout, name='logout'),
    path('profile/', profile, name='profile'),
]

