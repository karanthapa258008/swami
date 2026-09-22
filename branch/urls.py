from django.urls import path
from . import views

app_name="branch"

urlpatterns=[
    path("", views.index, name="home"),
    path("customer_types/", views.customer_types, name="customer_types"),
    path("edit_customer_types/<int:id>/", views.edit_customer_types, name="edit_customer_types"),
    path("delete_customer_types/<int:id>/", views.delete_customer_types, name="delete_customer_types"),
    path("customer-types/create/", views.customer_types_create, name="customer_types_create"),
    path("customer/", views.customer, name="customer"),
    path("customer_register/", views.customer_register, name="customer_register"),
    path("customer_edit/<int:pk>/", views.customer_edit, name="customer_edit"),
    path("customer_detail/<int:pk>/", views.customer_detail, name="customer_detail"),
    path("customer_delete/<int:pk>/", views.customer_delete, name="customer_delete"),
]