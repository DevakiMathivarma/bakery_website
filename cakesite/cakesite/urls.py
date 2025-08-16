# cakesite/urls.py
from django.contrib import admin
from django.urls import path, include
from core import views as account_views  # <-- your custom views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),   # all site pages
    path("accounts/", include("django.contrib.auth.urls")),

]
