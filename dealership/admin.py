from django.contrib import admin
from .models import *


# ============================================================
# DEALERSHIP
# ============================================================
@admin.register(Dealership)
class DealershipAdmin(admin.ModelAdmin):
    list_display = (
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

    list_filter = (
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

    ordering = ("-created_at",)

    def branch_count(self, obj):
        return obj.branches.count()
    branch_count.short_description = "Total Branches"


# ============================================================
# BRANCH
# ============================================================
@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = (
        "branch_code",
        "name",
        "dealership_id",
        "phone",
        "email",
        "city",
        "state",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "city",
        "state",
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

    ordering = ("-created_at",)


# ============================================================
# DEPARTMENT
# ============================================================
@admin.register(department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "branch_id",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "branch_id",
    )

    search_fields = ("name",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# EMPLOYEE
# ============================================================
@admin.register(employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "phone_primary",
        "designation",
        "department_id",
        "branch_id",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "branch_id",
        "department_id",
    )

    search_fields = (
        "name",
        "email",
        "phone_primary",
        "designation",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# CUSTOMER TYPE
# ============================================================
@admin.register(customer_type)
class CustomerTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_active",
        "created_at",
    )

    list_filter = ("is_active",)

    search_fields = ("name",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# CUSTOMER
# ============================================================
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "phone_primary",
        "customer_type",
        "branch_id",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "customer_type",
        "branch_id",
    )

    search_fields = (
        "name",
        "email",
        "phone_primary",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# CUSTOMER ADDRESS
# ============================================================
@admin.register(customer_address)
class CustomerAddressAdmin(admin.ModelAdmin):
    list_display = (
        "customer_id",
        "address_type",
        "address_line1",
        "city",
        "state",
        "pincode",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "address_type",
        "city",
        "state",
    )

    search_fields = (
        "customer_id__name",
        "address_line1",
        "city",
        "state",
        "pincode",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# CUSTOMER CONTACTS
# ============================================================
@admin.register(customer_contacts)
class CustomerContactAdmin(admin.ModelAdmin):
    list_display = (
        "customer_id",
        "name",
        "relationship",
        "mobile_number",
        "email",
        "is_active",
        "created_at",
    )

    list_filter = ("is_active",)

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

    ordering = ("-created_at",)


# ============================================================
# CUSTOMER DOCUMENTS
# ============================================================
@admin.register(customer_documents)
class CustomerDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "customer_id",
        "document_type",
        "document_number",
        "verified",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "verified",
        "document_type",
    )

    search_fields = (
        "customer_id__name",
        "document_type",
        "document_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# VEHICLE
# ============================================================
@admin.register(vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "registration_number",
        "make",
        "model",
        "variant",
        "customer_id",
        "branch_id",
        "fuel_type",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "make",
        "model",
        "fuel_type",
        "transmission_type",
    )

    search_fields = (
        "registration_number",
        "vin_number",
        "chassis_number",
        "engine_number",
        "customer_id__name",
        "make",
        "model",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# VEHICLE INSURANCE
# ============================================================
@admin.register(vehicle_insurance)
class VehicleInsuranceAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle_id",
        "provider_name",
        "policy_number",
        "policy_type",
        "policy_start_date",
        "policy_end_date",
        "premium_amount",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "policy_type",
        "provider_name",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "provider_name",
        "policy_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# VEHICLE WARRANTY
# ============================================================
@admin.register(vehicle_warenty)
class VehicleWarrantyAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle_id",
        "warranty_provider",
        "warranty_type",
        "warranty_start_date",
        "warranty_end_date",
        "kilometer_limit",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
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

    ordering = ("-created_at",)


# ============================================================
# VEHICLE DOCUMENTS
# ============================================================
@admin.register(vehicle_documents)
class VehicleDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle_id",
        "document_type",
        "document_number",
        "verified",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "verified",
        "document_type",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "document_type",
        "document_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)


# ============================================================
# SERVICE APPOINTMENT
# ============================================================
@admin.register(service_apointment)
class ServiceAppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "vehicle_id",
        "customer_id",
        "branch_id",
        "service_adviser",
        "appointment_date",
        "appointment_time",
        "service_type",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "service_type",
        "branch_id",
        "appointment_date",
    )

    search_fields = (
        "vehicle_id__registration_number",
        "customer_id__name",
        "service_adviser__name",
        "service_type",
    )

    readonly_fields = (
        "created_at",
        "updates_at",
    )

    ordering = ("-appointment_date", "-appointment_time")

    date_hierarchy = "appointment_date"


# ============================================================
# SERVICE JOB
# ============================================================
@admin.register(ServiceJob)
class ServiceJobAdmin(admin.ModelAdmin):
    list_display = (
        "job_card_number",
        "technitian_id",
        "appointment_id",
        "opening_km",
        "closing_km",
        "fuel_level",
        "status",
        "priority",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "technitian_id",
    )

    search_fields = (
        "job_card_number",
        "technitian_id__name",
        "appointment_id__vehicle_id__registration_number",
        "appointment_id__customer_id__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)

    def status_label(self, obj):
        return dict([
            (1, "Open"),
            (2, "In Progress"),
            (3, "Completed"),
            (4, "Cancelled"),
        ]).get(obj.status, "Unknown")
    status_label.short_description = "Status"

    def priority_label(self, obj):
        return dict([
            (1, "Low"),
            (2, "Medium"),
            (3, "High"),
        ]).get(obj.priority, "Unknown")
    priority_label.short_description = "Priority"


# ============================================================
# NOTIFICATION
# ============================================================
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "title",
        "notif_type",
        "reference_id",
        "is_read",
        "created_at",
    )

    list_filter = (
        "notif_type",
        "is_read",
        "created_at",
    )

    search_fields = (
        "customer__name",
        "customer__email",
        "customer__phone_primary",
        "title",
        "message",
    )

    readonly_fields = ("created_at",)

    ordering = ("-created_at",)