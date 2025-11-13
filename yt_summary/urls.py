from django.contrib import admin
from django.urls import path
from summary.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
]


