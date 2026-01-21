from django.urls import path, include
from . import views

urlpatterns = [
    # Root URL paths
    path('', views.home, name='home'),  # Accessible at http://127.0.0.1:8000/
    path('home/', views.home, name='home_page'),
    path('home', views.home, name='home'),  # Accessible at http://127.0.0.1:8000/home
    path('services', views.services, name='services'),
    path('pricing', views.pricing, name='pricing'),
    path('contact/', views.contact, name='contact'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('terms/', views.terms, name='terms'),
   

    # Prefixed /matdom/ paths
    path('matdom/', include([
        path('', views.home, name='matdom_home'),  # Accessible at /fxsilica/
        path('home', views.home, name='matdom_home_page'),  # Accessible at /fxsilica/home
        path('services', views.services, name='matdom_services'),
        path('pricing', views.pricing, name='matdom_pricing'),
        path('contact/', views.contact, name='contact'),
        path('portfolio/', views.portfolio, name='portfolio'),
        path('terms/', views.terms, name='terms'),
        

    ])),
    
    # API paths
    path('api/', include('matdom_app.api.urls')),
]
