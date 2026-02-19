from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from newspaper.views import logout_view  # EKLENDİ

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('newspaper.urls')),

    # GİRİŞ
    path(
        'accounts/login/',
        auth_views.LoginView.as_view(template_name='registration/login.html'),
        name='login'
    ),

    # ÇIKIŞ – kendi fonksiyonumuz
    path(
        'accounts/logout/',
        logout_view,
        name='logout'
    ),
]