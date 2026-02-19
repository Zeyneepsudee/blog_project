from django.urls import path
from . import views

app_name = "newspaper"

urlpatterns = [
    path("", views.home, name="home"),
    path("article/<int:pk>/", views.article_detail, name="article_detail"),

    path("article/<int:pk>/save/", views.toggle_save, name="toggle_save"),
    path("article/<int:pk>/like/", views.toggle_like, name="toggle_like"),

    path("profile/", views.profile, name="profile"),
    path("subscribe/", views.subscribe, name="subscribe"),
    path("logout/", views.logout_view, name="logout"),
]