from django.urls import path
from . import views

app_name="dealership"

urlpatterns=[
    path("", views.index, name="home"),
    path("branches", views.branches, name="branches"),
    path("branch_create", views.branch_create, name="branch_create"),
    path("edit_branch/<int:id>", views.edit_branch, name="edit_branch"),
]