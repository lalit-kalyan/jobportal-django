from django.urls import path
from .views import homeView, contactView, custom_404_view

urlpatterns = [
    path('', homeView, name='home'),
    path('contact/', contactView, name='contact'),
    path('404/', custom_404_view, name='page_not_found'),
]