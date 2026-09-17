from django.contrib import admin
from .models import Dealership, Branch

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
