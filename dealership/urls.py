from django.urls import path
from . import views

app_name="dealership"

urlpatterns=[
    path("auth/dealership/login", views.login_dealership, name="dealerauth"),
    path("auth/dealership/account_deactivated", views.account_deactivated, name="deactivatedac"),
    path("", views.index, name="home"),
    path("branches", views.branches, name="branches"),
    path("branch_create", views.branch_create, name="branch_create"),
    path("edit_branch/<int:id>", views.edit_branch, name="edit_branch"),
    path("delete_branch/<int:id>", views.delete_branch, name="delete_branch"),
    path("logout_dealrship", views.logout_dealership, name="logout_dealership"),




    # android Urls
    
]