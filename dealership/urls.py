from django.urls import path
from . import views

app_name="dealership"

urlpatterns=[
    path("", views.index, name="home")
]