from django.contrib import admin
from .models import *

# Register your models here.

@admin.register(Dealership)
class DealershipAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "legal_name",
        "gst_number",
        "branch_count",
        "phone",
        "email",
        "city",
        "state",
        "is_active",
        "created_at",
    )

    list_filter=(
        "is_active",
        "state",
        "city",
    )

    search_fields = (
        "name",
        "legal_name",
        "gst_number",
        "pan_number",
        "phone",
        "email",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

    def branch_count(self, obj):
        return obj.branches.count()
    branch_count.short_description = "Total Branches"


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display=(
        "branch_code",
        "name", 
        "dealership_id",
        "phone",
        "email",
        "address",
        "city",
        "state",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
        "city",
    )

    search_fields = (
        "name",
        "branch_code",
        "city",
        "state",
        "pincode",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(department)
class departmentAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "branch_id",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "name",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )


@admin.register(employee)
class employeeAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "email",
        "phone_primary",
        "department_id",
        "branch_id",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "name",
        "email",
        "phone",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(customer_type)
class customer_typeAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "name",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(Customer)
class customerAdmin(admin.ModelAdmin):
    list_display=(
        "name",
        "email",
        "phone_primary",
        "customer_type",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "name",
        "email",
        "phone",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(customer_address)
class customer_addressAdmin(admin.ModelAdmin):
    list_display=(
        "customer_id",
        "address_line1",
        "address_line2",
        "city",
        "state",
        "pincode",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "customer_id__name",
        "city",
        "state",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(customer_contacts)
class customer_contactAdmin(admin.ModelAdmin):
    list_display=(
        "customer_id",
        "name",
        "mobile_number",
        "email",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "customer_id__name",
        "name",
        "mobile_number",
        "email",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(customer_documents)
class customer_documentAdmin(admin.ModelAdmin):
    list_display=(
        "customer_id",
        "document_type",
        "document_file",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
    )

    search_fields = (
        "customer_id__name",
        "document_type",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )
@admin.register(vehicle)
class vehicleAdmin(admin.ModelAdmin):
    list_display=(
        "registration_number",
        "customer_id",
        "registration_date",
        "make",
        "model",
        "variant",
        "fuel_type",
        "transmission_type",
        "color",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
        "make",
        "model",
    )

    search_fields = (
        "registration_number",
        "customer_id__first_name",
        "customer_id__last_name",
        "make",
        "model",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

class vehicle_insuranceAdmin(admin.ModelAdmin):
    list_display=(
        "vehicle_id",
        "provider_name",
        "policy_number",
        "policy_start_date",
        "policy_end_date",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
        "insurance_company",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "insurance_company",
        "policy_number",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(vehicle_warenty)
class vehicle_warentyAdmin(admin.ModelAdmin):
    list_display=(
        "vehicle_id",
        "warranty_provider",
        "warranty_start_date",
        "warranty_end_date",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
        "warranty_provider",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "warranty_provider",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

@admin.register(vehicle_documents)
class vehicle_documentAdmin(admin.ModelAdmin):
    list_display=(
        "vehicle_id",
        "document_type",
        "document_file",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at", 
        "document_type",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "document_type",
    )

    readonly_fields = (
        "created_at", 
        "updated_at",
    )

    ordering = (
        "-created_at",
    )