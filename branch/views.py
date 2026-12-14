from django.shortcuts import render, get_object_or_404, redirect
from decimal import Decimal, InvalidOperation
from decimal import Decimal, ROUND_HALF_UP
from django.contrib import messages
from dealership.models import *
from django.core.paginator import Paginator
from django.db.models import Q, Count, F, ExpressionWrapper, DecimalField, Sum
from django.db.models.functions import Coalesce
from django.db import transaction
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import timedelta


# Create your views here.

def index(request):
    today = timezone.now().date()
    thirty_days_ago = today - timedelta(days=30)

    # ============================================================
    # KPI COUNTS
    # ============================================================
    total_customers = Customer.objects.filter(is_active=1).count()
    total_vehicles = vehicle.objects.filter(is_active=1).count()
    total_employees = employee.objects.filter(is_active=1).count()
    total_branches = Branch.objects.filter(is_active=1).count()

    # Appointments
    total_appointments = service_apointment.objects.count()
    todays_appointments = service_apointment.objects.filter(appointment_date=today).count()
    pending_appointments = service_apointment.objects.filter(status="Pending").count()
    completed_appointments = service_apointment.objects.filter(status="Completed").count()

    # Service Jobs
    total_jobs = ServiceJob.objects.count()
    open_jobs = ServiceJob.objects.filter(status=1).count()
    in_progress_jobs = ServiceJob.objects.filter(status=2).count()
    completed_jobs = ServiceJob.objects.filter(status=3).count()

    # ============================================================
    # GROWTH / TRENDS
    # ============================================================
    new_customers_last_30 = Customer.objects.filter(
        created_at__date__gte=thirty_days_ago
    ).count()

    new_vehicles_last_30 = vehicle.objects.filter(
        created_at__date__gte=thirty_days_ago
    ).count()

    new_appointments_last_30 = service_apointment.objects.filter(
        appointment_date__gte=thirty_days_ago
    ).count()

    # ============================================================
    # RECENT ACTIVITY
    # ============================================================
    recent_customers = Customer.objects.order_by("-created_at")[:5]
    recent_appointments = service_apointment.objects.select_related(
        "customer_id", "vehicle_id", "service_adviser"
    ).order_by("-appointment_date", "-appointment_time")[:5]
    recent_jobs = ServiceJob.objects.select_related(
        "technitian_id", "appointment_id__vehicle_id"
    ).order_by("-created_at")[:5]

    # ============================================================
    # UPCOMING APPOINTMENTS (next 7 days)
    # ============================================================
    upcoming_appointments = service_apointment.objects.select_related(
        "customer_id", "vehicle_id", "service_adviser"
    ).filter(
        appointment_date__gte=today,
        appointment_date__lte=today + timedelta(days=7),
    ).exclude(status="Cancelled").order_by("appointment_date", "appointment_time")[:6]

    # ============================================================
    # SERVICE JOB STATUS BREAKDOWN
    # ============================================================
    job_status_breakdown = {
        "open": open_jobs,
        "in_progress": in_progress_jobs,
        "completed": completed_jobs,
        "cancelled": ServiceJob.objects.filter(status=4).count(),
    }

    # ============================================================
    # APPOINTMENT STATUS BREAKDOWN
    # ============================================================
    appointment_status_breakdown = {
        "pending": pending_appointments,
        "confirmed": service_apointment.objects.filter(status="Confirmed").count(),
        "in_progress": service_apointment.objects.filter(status="In Progress").count(),
        "completed": completed_appointments,
        "cancelled": service_apointment.objects.filter(status="Cancelled").count(),
    }

    # ============================================================
    # TOP BRANCHES (by customer count)
    # ============================================================
    top_branches = Branch.objects.filter(is_active=1).annotate(
        customer_count=Count("customers", filter=Q(customers__is_active=1)),
        vehicle_count=Count("vehicles", filter=Q(vehicles__is_active=1)),
        employee_count=Count("employees", filter=Q(employees__is_active=1)),
    ).order_by("-customer_count")[:5]

    # ============================================================
    # TOP SERVICE ADVISERS (by appointment count)
    # ============================================================
    top_advisers = employee.objects.filter(is_active=1).annotate(
        appointment_count=Count("appointment_jobs"),
        job_count=Count("service_jobs"),
    ).order_by("-appointment_count")[:5]

    # ============================================================
    # VEHICLE STATS
    # ============================================================
    vehicle_by_fuel = vehicle.objects.filter(is_active=1).values("fuel_type").annotate(
        count=Count("id")
    ).order_by("-count")[:5]

    # ============================================================
    # INSURANCE EXPIRING SOON (next 30 days)
    # ============================================================
    expiring_insurance = vehicle_insurance.objects.select_related(
        "vehicle_id__customer_id"
    ).filter(
        is_active=1,
        policy_end_date__gte=today,
        policy_end_date__lte=today + timedelta(days=30),
    ).order_by("policy_end_date")[:5]

    # ============================================================
    # LAST 7 DAYS APPOINTMENT TREND (for chart)
    # ============================================================
    daily_appointments = []
    daily_labels = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        count = service_apointment.objects.filter(appointment_date=d).count()
        daily_appointments.append(count)
        daily_labels.append(d.strftime("%a"))

    context = {
        # KPIs
        "total_customers": total_customers,
        "total_vehicles": total_vehicles,
        "total_employees": total_employees,
        "total_branches": total_branches,
        "total_appointments": total_appointments,
        "todays_appointments": todays_appointments,
        "pending_appointments": pending_appointments,
        "completed_appointments": completed_appointments,

        # Jobs
        "total_jobs": total_jobs,
        "open_jobs": open_jobs,
        "in_progress_jobs": in_progress_jobs,
        "completed_jobs": completed_jobs,

        # Growth
        "new_customers_last_30": new_customers_last_30,
        "new_vehicles_last_30": new_vehicles_last_30,
        "new_appointments_last_30": new_appointments_last_30,

        # Recent
        "recent_customers": recent_customers,
        "recent_appointments": recent_appointments,
        "recent_jobs": recent_jobs,
        "upcoming_appointments": upcoming_appointments,

        # Breakdowns
        "job_status_breakdown": job_status_breakdown,
        "appointment_status_breakdown": appointment_status_breakdown,

        # Lists
        "top_branches": top_branches,
        "top_advisers": top_advisers,
        "vehicle_by_fuel": vehicle_by_fuel,
        "expiring_insurance": expiring_insurance,

        # Chart data
        "daily_labels": daily_labels,
        "daily_appointments": daily_appointments,
    }
    return render(request, "branch/index.html", context)


def department_list(request):
    departments = department.objects.select_related("branch_id").order_by("-created_at")

    # ---- Search ----
    q = request.GET.get("q", "").strip()
    if q:
        departments = departments.filter(name__icontains=q)

    # ---- Filter by branch ----
    branch_id = request.GET.get("branch_id", "")
    if branch_id:
        departments = departments.filter(branch_id_id=branch_id)

    # ---- Filter by status ----
    is_active = request.GET.get("is_active", "")
    if is_active in ("0", "1"):
        departments = departments.filter(is_active=int(is_active))

    # ---- Pagination ----
    paginator = Paginator(departments, 10)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "departments": page_obj.object_list,
        "total_count": departments.count(),
        "branches": Branch.objects.filter(is_active=1),
        "q": q,
        "selected_branch": branch_id,
        "selected_active": is_active,
    }
    return render(request, "branch/department_list.html", context)


def department_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        branch_id = request.POST.get("branch_id")
        is_active = request.POST.get("is_active", 1)

        if not name or not branch_id:
            messages.error(request, "Name and Branch are required.")
        else:
            department.objects.create(
                name=name,
                branch_id_id=branch_id,
                is_active=int(is_active),
            )
            messages.success(request, "Department created successfully.")
            return redirect("branch:department_list")

    context = {"branches": Branch.objects.filter(is_active=1)}
    return render(request, "branch/department_create.html", context)


def department_edit(request, pk):
    dept = get_object_or_404(department, pk=pk)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        branch_id = request.POST.get("branch_id")
        is_active = request.POST.get("is_active", 1)

        if not name or not branch_id:
            messages.error(request, "Name and Branch are required.")
        else:
            dept.name = name
            dept.branch_id_id = branch_id
            dept.is_active = int(is_active)
            dept.save()
            messages.success(request, "Department updated successfully.")
            return redirect("branch:department_list")

    context = {
        "department": dept,
        "branches": Branch.objects.filter(is_active=1),
    }
    return render(request, "branch/department_edit.html", context)


@require_POST
def department_delete(request, pk):
    dept = get_object_or_404(department, pk=pk)
    name = dept.name
    dept.delete()
    messages.success(request, f"Department '{name}' deleted successfully.")
    return redirect("branch:department_list")


def employee_list(request):
    employees = employee.objects.select_related("branch_id", "department_id").order_by("-created_at")

    # Search
    q = request.GET.get("q", "").strip()
    if q:
        employees = employees.filter(
            Q(name__icontains=q)
            | Q(email__icontains=q)
            | Q(phone_primary__icontains=q)
            | Q(designation__icontains=q)
        )

    # Filter by branch
    branch_id = request.GET.get("branch_id", "")
    if branch_id:
        employees = employees.filter(branch_id_id=branch_id)

    # Filter by department
    department_id = request.GET.get("department_id", "")
    if department_id:
        employees = employees.filter(department_id_id=department_id)

    # Filter by status
    is_active = request.GET.get("is_active", "")
    if is_active in ("0", "1"):
        employees = employees.filter(is_active=int(is_active))

    paginator = Paginator(employees, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "page_obj": page_obj,
        "employees": page_obj.object_list,
        "total_count": employees.count(),
        "branches": Branch.objects.filter(is_active=1),
        "departments": department.objects.filter(is_active=1),
        "q": q,
        "selected_branch": branch_id,
        "selected_department": department_id,
        "selected_active": is_active,
    }
    return render(request, "branch/employee_list.html", context)


# ============================================================
# CREATE
# ============================================================
def employee_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        branch_id = request.POST.get("branch_id")
        department_id = request.POST.get("department_id")

        if not name or not branch_id or not department_id:
            messages.error(request, "Name, Branch and Department are required.")
        else:
            employee.objects.create(
                branch_id_id=branch_id,
                department_id_id=department_id,
                name=name,
                gender=request.POST.get("gender"),
                date_of_birth=request.POST.get("date_of_birth"),
                phone_primary=request.POST.get("phone_primary"),
                phone_secondary=request.POST.get("phone_secondary") or None,
                email=request.POST.get("email"),
                designation=request.POST.get("designation"),
                under_supervisor=request.POST.get("under_supervisor") or None,
                is_active=int(request.POST.get("is_active", 1)),
            )
            messages.success(request, "Employee created successfully.")
            return redirect("branch:employee_list")

    context = {
        "branches": Branch.objects.filter(is_active=1),
        "departments": department.objects.filter(is_active=1),
    }
    return render(request, "branch/employee_create.html", context)


# ============================================================
# EDIT
# ============================================================
def employee_edit(request, pk):
    emp = get_object_or_404(employee, pk=pk)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        branch_id = request.POST.get("branch_id")
        department_id = request.POST.get("department_id")

        if not name or not branch_id or not department_id:
            messages.error(request, "Name, Branch and Department are required.")
        else:
            emp.branch_id_id = branch_id
            emp.department_id_id = department_id
            emp.name = name
            emp.gender = request.POST.get("gender")
            emp.date_of_birth = request.POST.get("date_of_birth")
            emp.phone_primary = request.POST.get("phone_primary")
            emp.phone_secondary = request.POST.get("phone_secondary") or None
            emp.email = request.POST.get("email")
            emp.designation = request.POST.get("designation")
            emp.under_supervisor = request.POST.get("under_supervisor") or None
            emp.is_active = int(request.POST.get("is_active", 1))
            emp.save()
            messages.success(request, "Employee updated successfully.")
            return redirect("branch:employee_list")

    context = {
        "employee": emp,
        "branches": Branch.objects.filter(is_active=1),
        "departments": department.objects.filter(is_active=1),
    }
    return render(request, "branch/employee_edit.html", context)


# ============================================================
# DETAIL
# ============================================================
def employee_detail(request, pk):
    emp = get_object_or_404(
        employee.objects.select_related("branch_id", "department_id"),
        pk=pk,
    )
    context = {"employee": emp}
    return render(request, "branch/employee_detail.html", context)


# ============================================================
# DELETE
# ============================================================
@require_POST
def employee_delete(request, pk):
    emp = get_object_or_404(employee, pk=pk)
    name = emp.name
    emp.delete()
    messages.success(request, f"Employee '{name}' deleted successfully.")
    return redirect("branch:employee_list")


def vehicle_list(request):
    vehicles = vehicle.objects.select_related(
        "customer_id", "branch_id"
    ).order_by("-created_at")

    q = request.GET.get("q", "").strip()
    if q:
        vehicles = vehicles.filter(
            Q(vin_number__icontains=q)
            | Q(registration_number__icontains=q)
            | Q(make__icontains=q)
            | Q(model__icontains=q)
            | Q(customer_id__name__icontains=q)
        )

    branch_id = request.GET.get("branch_id", "")
    if branch_id:
        vehicles = vehicles.filter(branch_id_id=branch_id)

    customer_id = request.GET.get("customer_id", "")
    if customer_id:
        vehicles = vehicles.filter(customer_id_id=customer_id)

    fuel_type = request.GET.get("fuel_type", "")
    if fuel_type:
        vehicles = vehicles.filter(fuel_type=fuel_type)

    is_active = request.GET.get("is_active", "")
    if is_active in ("0", "1"):
        vehicles = vehicles.filter(is_active=int(is_active))

    paginator = Paginator(vehicles, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "page_obj": page_obj,
        "vehicles": page_obj.object_list,
        "total_count": vehicles.count(),
        "branches": Branch.objects.filter(is_active=1),
        "customers": Customer.objects.filter(is_active=1)[:200],
        "q": q,
        "selected_branch": branch_id,
        "selected_customer": customer_id,
        "selected_fuel": fuel_type,
        "selected_active": is_active,
    }
    return render(request, "branch/vehicle_list.html", context)


# ============================================================
# CREATE (with related records)
# ============================================================
def vehicle_create(request):
    if request.method == "POST":
        try:
            with transaction.atomic():
                # ---- 1. Vehicle ----
                v = vehicle.objects.create(
                    customer_id_id=request.POST.get("customer_id"),
                    branch_id_id=request.POST.get("branch_id"),
                    vin_number=request.POST.get("vin_number"),
                    registration_number=request.POST.get("registration_number"),
                    chassis_number=request.POST.get("chassis_number"),
                    engine_number=request.POST.get("engine_number"),
                    registration_date=request.POST.get("registration_date"),
                    make=request.POST.get("make"),
                    model=request.POST.get("model"),
                    variant=request.POST.get("variant"),
                    fuel_type=request.POST.get("fuel_type"),
                    transmission_type=request.POST.get("transmission_type"),
                    color=request.POST.get("color"),
                    manufacturing_year=request.POST.get("manufacturing_year"),
                    manufacturer_month=request.POST.get("manufacturer_month"),
                    purchase_date=request.POST.get("purchase_date"),
                    purchase_price=request.POST.get("purchase_price") or 0,
                    odometer_reading=request.POST.get("odometer_reading") or 0,
                    is_active=int(request.POST.get("is_active", 1)),
                )

                # ---- 2. Insurance (optional) ----
                if request.POST.get("ins_provider_name"):
                    vehicle_insurance.objects.create(
                        vehicle_id=v,
                        provider_name=request.POST.get("ins_provider_name"),
                        policy_number=request.POST.get("ins_policy_number"),
                        policy_type=request.POST.get("ins_policy_type"),
                        policy_start_date=request.POST.get("ins_start_date"),
                        policy_end_date=request.POST.get("ins_end_date"),
                        premium_amount=request.POST.get("ins_premium_amount") or 0,
                        insured_amount=request.POST.get("ins_insured_amount") or 0,
                        agent_name=request.POST.get("ins_agent_name") or "",
                        agent_contact=request.POST.get("ins_agent_contact") or "",
                        agent_email=request.POST.get("ins_agent_email") or "",
                        document_file=request.FILES.get("ins_document_file"),
                    )

                # ---- 3. Warranty (optional) ----
                if request.POST.get("war_provider"):
                    vehicle_warenty.objects.create(
                        vehicle_id=v,
                        warranty_provider=request.POST.get("war_provider"),
                        warranty_type=request.POST.get("war_type"),
                        warranty_start_date=request.POST.get("war_start_date"),
                        warranty_end_date=request.POST.get("war_end_date"),
                        kilometer_limit=request.POST.get("war_km_limit") or 0,
                        warranty_terms=request.POST.get("war_terms") or "",
                        document_file=request.FILES.get("war_document_file"),
                    )

                # ---- 4. Documents (multiple) ----
                doc_types = request.POST.getlist("doc_document_type[]")
                doc_numbers = request.POST.getlist("doc_document_number[]")
                doc_files = request.FILES.getlist("doc_document_file[]")
                doc_issued = request.POST.getlist("doc_issued_date[]")
                doc_expiry = request.POST.getlist("doc_expiry_date[]")
                doc_remarks = request.POST.getlist("doc_remarks[]")

                for i in range(len(doc_types)):
                    if not doc_types[i]:
                        continue
                    vehicle_documents.objects.create(
                        vehicle_id=v,
                        document_type=doc_types[i],
                        document_number=doc_numbers[i],
                        document_file=doc_files[i] if i < len(doc_files) else None,
                        issued_date=doc_issued[i] or None,
                        expiry_date=doc_expiry[i] or None,
                        remarks=doc_remarks[i] or None,
                        uploaded_by=request.user.username if request.user.is_authenticated else None,
                    )

            messages.success(request, "Vehicle created successfully.")
            return redirect("branch:vehicle_list")

        except Exception as e:
            messages.error(request, f"Error creating vehicle: {e}")
            return redirect("branch:vehicle_create")

    context = {
        "branches": Branch.objects.filter(is_active=1),
        "customers": Customer.objects.filter(is_active=1),
    }
    return render(request, "branch/vehicle_create.html", context)


# ============================================================
# EDIT
# ============================================================
def vehicle_edit(request, pk):
    v = get_object_or_404(vehicle, pk=pk)
    insurance = v.vehicle_insurances.first()
    warranty = v.vehicle_warranties.first()
    documents = v.vehicle_documents.all()

    if request.method == "POST":
        try:
            with transaction.atomic():
                # ---- Vehicle ----
                v.customer_id_id = request.POST.get("customer_id")
                v.branch_id_id = request.POST.get("branch_id")
                v.vin_number = request.POST.get("vin_number")
                v.registration_number = request.POST.get("registration_number")
                v.chassis_number = request.POST.get("chassis_number")
                v.engine_number = request.POST.get("engine_number")
                v.registration_date = request.POST.get("registration_date")
                v.make = request.POST.get("make")
                v.model = request.POST.get("model")
                v.variant = request.POST.get("variant")
                v.fuel_type = request.POST.get("fuel_type")
                v.transmission_type = request.POST.get("transmission_type")
                v.color = request.POST.get("color")
                v.manufacturing_year = request.POST.get("manufacturing_year")
                v.manufacturer_month = request.POST.get("manufacturer_month")
                v.purchase_date = request.POST.get("purchase_date")
                v.purchase_price = request.POST.get("purchase_price") or 0
                v.odometer_reading = request.POST.get("odometer_reading") or 0
                v.is_active = int(request.POST.get("is_active", 1))
                v.save()

                # ---- Insurance ----
                if request.POST.get("ins_provider_name"):
                    if insurance:
                        insurance.provider_name = request.POST.get("ins_provider_name")
                        insurance.policy_number = request.POST.get("ins_policy_number")
                        insurance.policy_type = request.POST.get("ins_policy_type")
                        insurance.policy_start_date = request.POST.get("ins_start_date")
                        insurance.policy_end_date = request.POST.get("ins_end_date")
                        insurance.premium_amount = request.POST.get("ins_premium_amount") or 0
                        insurance.insured_amount = request.POST.get("ins_insured_amount") or 0
                        insurance.agent_name = request.POST.get("ins_agent_name") or ""
                        insurance.agent_contact = request.POST.get("ins_agent_contact") or ""
                        insurance.agent_email = request.POST.get("ins_agent_email") or ""
                        if request.FILES.get("ins_document_file"):
                            insurance.document_file = request.FILES.get("ins_document_file")
                        insurance.save()
                    else:
                        vehicle_insurance.objects.create(
                            vehicle_id=v,
                            provider_name=request.POST.get("ins_provider_name"),
                            policy_number=request.POST.get("ins_policy_number"),
                            policy_type=request.POST.get("ins_policy_type"),
                            policy_start_date=request.POST.get("ins_start_date"),
                            policy_end_date=request.POST.get("ins_end_date"),
                            premium_amount=request.POST.get("ins_premium_amount") or 0,
                            insured_amount=request.POST.get("ins_insured_amount") or 0,
                            agent_name=request.POST.get("ins_agent_name") or "",
                            agent_contact=request.POST.get("ins_agent_contact") or "",
                            agent_email=request.POST.get("ins_agent_email") or "",
                            document_file=request.FILES.get("ins_document_file"),
                        )

                # ---- Warranty ----
                if request.POST.get("war_provider"):
                    if warranty:
                        warranty.warranty_provider = request.POST.get("war_provider")
                        warranty.warranty_type = request.POST.get("war_type")
                        warranty.warranty_start_date = request.POST.get("war_start_date")
                        warranty.warranty_end_date = request.POST.get("war_end_date")
                        warranty.kilometer_limit = request.POST.get("war_km_limit") or 0
                        warranty.warranty_terms = request.POST.get("war_terms") or ""
                        if request.FILES.get("war_document_file"):
                            warranty.document_file = request.FILES.get("war_document_file")
                        warranty.save()
                    else:
                        vehicle_warenty.objects.create(
                            vehicle_id=v,
                            warranty_provider=request.POST.get("war_provider"),
                            warranty_type=request.POST.get("war_type"),
                            warranty_start_date=request.POST.get("war_start_date"),
                            warranty_end_date=request.POST.get("war_end_date"),
                            kilometer_limit=request.POST.get("war_km_limit") or 0,
                            warranty_terms=request.POST.get("war_terms") or "",
                            document_file=request.FILES.get("war_document_file"),
                        )

                # ---- Documents: replace all ----
                v.vehicle_documents.all().delete()
                doc_types = request.POST.getlist("doc_document_type[]")
                doc_numbers = request.POST.getlist("doc_document_number[]")
                doc_files = request.FILES.getlist("doc_document_file[]")
                doc_issued = request.POST.getlist("doc_issued_date[]")
                doc_expiry = request.POST.getlist("doc_expiry_date[]")
                doc_remarks = request.POST.getlist("doc_remarks[]")

                file_idx = 0
                for i in range(len(doc_types)):
                    if not doc_types[i]:
                        continue
                    file_obj = doc_files[file_idx] if file_idx < len(doc_files) else None
                    if file_obj:
                        file_idx += 1
                    vehicle_documents.objects.create(
                        vehicle_id=v,
                        document_type=doc_types[i],
                        document_number=doc_numbers[i],
                        document_file=file_obj,
                        issued_date=doc_issued[i] or None,
                        expiry_date=doc_expiry[i] or None,
                        remarks=doc_remarks[i] or None,
                        uploaded_by=request.user.username if request.user.is_authenticated else None,
                    )

            messages.success(request, "Vehicle updated successfully.")
            return redirect("branch:vehicle_list")

        except Exception as e:
            messages.error(request, f"Error updating vehicle: {e}")
            return redirect("branch:vehicle_edit", pk=pk)

    context = {
        "vehicle": v,
        "insurance": insurance,
        "warranty": warranty,
        "documents": documents,
        "branches": Branch.objects.filter(is_active=1),
        "customers": Customer.objects.filter(is_active=1),
    }
    return render(request, "branch/vehicle_edit.html", context)


# ============================================================
# DETAIL
# ============================================================
def vehicle_detail(request, pk):
    v = get_object_or_404(
        vehicle.objects.select_related("customer_id", "branch_id"),
        pk=pk,
    )
    context = {
        "vehicle": v,
        "insurances": v.vehicle_insurances.all(),
        "warranties": v.vehicle_warranties.all(),
        "documents": v.vehicle_documents.all(),
    }
    return render(request, "branch/vehicle_detail.html", context)


# ============================================================
# DELETE
# ============================================================
@require_POST
def vehicle_delete(request, pk):
    v = get_object_or_404(vehicle, pk=pk)
    label = str(v)
    v.delete()
    messages.success(request, f"Vehicle '{label}' deleted successfully.")
    return redirect("branch:vehicle_list")



def customer_types(request):
    customer_types_list = customer_type.objects.all().order_by("-created_at")
    context = {
        "customer_types": customer_types_list,
    }
    return render(request, "branch/customer_types.html", context)

def customer_types_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        is_active = request.POST.get("is_active", 1)
        if not name:
            messages.error(request, "Customer Type Name is required.")
            return render(request, "branch/customer_types_create.html")
        if customer_type.objects.filter(name__iexact=name.strip()).exists():
            messages.error(request, f"Customer type '{name}' already exists.")
            return render(request, "branch/customer_types_create.html")
        customer_type.objects.create(name=name.strip(), is_active=int(is_active),)
        messages.success(request, "Customer type created successfully.")
        return redirect("branch:customer_types")
    return render(request, "branch/customer_types_create.html")

def edit_customer_types(request, id):
    customer_type_obj = customer_type.objects.filter(id=id).first()

    if request.method == "POST":
        name = request.POST.get("name")
        is_active = request.POST.get("is_active", 1)

        if not name:
            messages.error(request, "Customer Type Name is required.")
            return render(request, "branch/edit_customer_types.html", {"customer_type": customer_type_obj})

        if customer_type.objects.filter(name__iexact=name.strip()).exclude(id=id).exists():
            messages.error(request, f"Customer type '{name}' already exists.")
            return render(request, "branch/edit_customer_types.html", {"customer_type": customer_type_obj})

        customer_type_obj.name = name.strip()
        customer_type_obj.is_active = int(is_active)
        customer_type_obj.save()

        messages.success(request, "Customer type updated successfully.")
        return redirect("branch:customer_types")

    return render(request, "branch/edit_customer_types.html", {"customer_type": customer_type_obj})

def delete_customer_types(request, id):
    customer_type_obj = customer_type.objects.filter(id=id).first()
    if customer_type_obj:
        customer_type_obj.delete()
        messages.success(request, "Customer type deleted successfully.")
    return redirect("branch:customer_types")

def customer(request):
    customers = Customer.objects.select_related("branch_id").order_by("-created_at")

    # ---- Search ----
    q = request.GET.get("q", "").strip()
    if q:
        customers = customers.filter(
            Q(name__icontains=q)
            | Q(phone_primary__icontains=q)
            | Q(email__icontains=q)
            | Q(company_name__icontains=q)
        )

    # ---- Filters ----
    branch_id = request.GET.get("branch_id", "")
    if branch_id:
        customers = customers.filter(branch_id_id=branch_id)

    customer_type_filter = request.GET.get("customer_type", "")
    if customer_type_filter:
        customers = customers.filter(customer_type=customer_type_filter)

    is_active = request.GET.get("is_active", "")
    if is_active in ("0", "1"):
        customers = customers.filter(is_active=int(is_active))

    # ---- Pagination ----
    paginator = Paginator(customers, 10)  # 10 per page
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "customers": page_obj.object_list,
        "total_count": customers.count(),
        "branches": Branch.objects.filter(is_active=1),
        "customer_types": customer_type.objects.filter(is_active=1),
        "q": q,
        "selected_branch": branch_id,
        "selected_type": customer_type_filter,
        "selected_active": is_active,
    }
    return render(request, "branch/customer.html", context)

def customer_register(request):
    if request.method == "POST":
        try:
            with transaction.atomic():
                customer = Customer.objects.create(
                    branch_id_id=request.POST.get("branch_id"),
                    name=request.POST.get("name"),
                    gender=request.POST.get("gender"),
                    date_of_birth=request.POST.get("date_of_birth"),
                    phone_primary=request.POST.get("phone_primary"),
                    phone_secondary=request.POST.get("phone_secondary") or None,
                    email=request.POST.get("email"),
                    occupation=request.POST.get("occupation"),
                    company_name=request.POST.get("company_name"),
                    customer_type=request.POST.get("customer_type"),
                    source=request.POST.get("source"),
                    preferred_contact_method=request.POST.get("preferred_contact_method"),
                    preferred_language=request.POST.get("preferred_language"),
                    assigned_salesperson=request.POST.get("assigned_salesperson"),
                    is_active=int(request.POST.get("is_active", 1)),
                )

                customer_address.objects.create(
                    customer_id=customer,
                    address_type=request.POST.get("address_type"),
                    address_line1=request.POST.get("address_line1"),
                    address_line2=request.POST.get("address_line2") or None,
                    landmark=request.POST.get("landmark") or None,
                    city=request.POST.get("city"),
                    district=request.POST.get("district"),
                    state=request.POST.get("state"),
                    pincode=request.POST.get("pincode"),
                )

                doc_types = request.POST.getlist("doc_document_type[]")
                doc_numbers = request.POST.getlist("doc_document_number[]")
                doc_files = request.FILES.getlist("doc_document_file[]")
                doc_issued = request.POST.getlist("doc_issued_date[]")
                doc_expiry = request.POST.getlist("doc_expiry_date[]")
                doc_remarks = request.POST.getlist("doc_remarks[]")

                for i in range(len(doc_types)):
                    if not doc_types[i]:
                        continue
                    file_obj = doc_files[i] if i < len(doc_files) else None
                    customer_documents.objects.create(
                        customer_id=customer,
                        document_type=doc_types[i],
                        document_number=doc_numbers[i],
                        document_file=file_obj,
                        issued_date=doc_issued[i] or None,
                        expiry_date=doc_expiry[i] or None,
                        remarks=doc_remarks[i] or None,
                        uploaded_by=request.user.username if request.user.is_authenticated else None,
                    )

                c_names = request.POST.getlist("contact_name[]")
                c_rels = request.POST.getlist("contact_relationship[]")
                c_mobiles = request.POST.getlist("contact_mobile_number[]")
                c_emails = request.POST.getlist("contact_email[]")

                for i in range(len(c_names)):
                    if not c_names[i]:
                        continue
                    customer_contacts.objects.create(
                        customer_id=customer,
                        name=c_names[i],
                        relationship=c_rels[i],
                        mobile_number=c_mobiles[i],
                        email=c_emails[i],
                    )

            messages.success(request, "Customer registered successfully.")
            return redirect("branch:customer_register")

        except Exception as e:
            messages.error(request, f"Error creating customer: {e}")
            return redirect("branch:customer_register")

    context = {
        "branches": Branch.objects.filter(is_active=1),
        "customer_types": customer_type.objects.filter(is_active=1),
    }
    return render(request, "branch/customer_register.html", context)



def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    address = customer.customer_addresses.first()
    documents = customer.customer_documents.all()
    contacts = customer.customer_contacts.all()

    if request.method == "POST":
        try:
            with transaction.atomic():
                # ---------- 1. Update Customer ----------
                customer.branch_id_id = request.POST.get("branch_id")
                customer.name = request.POST.get("name")
                customer.gender = request.POST.get("gender")
                customer.date_of_birth = request.POST.get("date_of_birth")
                customer.phone_primary = request.POST.get("phone_primary")
                customer.phone_secondary = request.POST.get("phone_secondary") or None
                customer.email = request.POST.get("email")
                customer.occupation = request.POST.get("occupation")
                customer.company_name = request.POST.get("company_name")
                customer.customer_type = request.POST.get("customer_type")
                customer.source = request.POST.get("source")
                customer.preferred_contact_method = request.POST.get("preferred_contact_method")
                customer.preferred_language = request.POST.get("preferred_language")
                customer.assigned_salesperson = request.POST.get("assigned_salesperson")
                customer.is_active = int(request.POST.get("is_active", 1))
                customer.save()

                # ---------- 2. Update / Create Address ----------
                if address:
                    address.address_type = request.POST.get("address_type")
                    address.address_line1 = request.POST.get("address_line1")
                    address.address_line2 = request.POST.get("address_line2") or None
                    address.landmark = request.POST.get("landmark") or None
                    address.city = request.POST.get("city")
                    address.district = request.POST.get("district")
                    address.state = request.POST.get("state")
                    address.pincode = request.POST.get("pincode")
                    address.save()
                else:
                    customer_address.objects.create(
                        customer_id=customer,
                        address_type=request.POST.get("address_type"),
                        address_line1=request.POST.get("address_line1"),
                        address_line2=request.POST.get("address_line2") or None,
                        landmark=request.POST.get("landmark") or None,
                        city=request.POST.get("city"),
                        district=request.POST.get("district"),
                        state=request.POST.get("state"),
                        pincode=request.POST.get("pincode"),
                    )

                # ---------- 3. Replace Documents ----------
                customer.customer_documents.all().delete()

                doc_ids       = request.POST.getlist("doc_id[]")
                doc_types     = request.POST.getlist("doc_document_type[]")
                doc_numbers   = request.POST.getlist("doc_document_number[]")
                doc_files     = request.FILES.getlist("doc_document_file[]")
                doc_issued    = request.POST.getlist("doc_issued_date[]")
                doc_expiry    = request.POST.getlist("doc_expiry_date[]")
                doc_remarks   = request.POST.getlist("doc_remarks[]")

                # Track which files map to which row (only when user picks a new file)
                file_index = 0
                for i in range(len(doc_types)):
                    if not doc_types[i]:
                        continue
                    # Determine file for this row (only if user uploaded one)
                    file_obj = None
                    # We treat doc_files as positional; if empty, skip
                    if file_index < len(doc_files):
                        file_obj = doc_files[file_index]
                        file_index += 1

                    customer_documents.objects.create(
                        customer_id=customer,
                        document_type=doc_types[i],
                        document_number=doc_numbers[i],
                        document_file=file_obj,
                        issued_date=doc_issued[i] or None,
                        expiry_date=doc_expiry[i] or None,
                        remarks=doc_remarks[i] or None,
                        uploaded_by=request.user.username if request.user.is_authenticated else None,
                    )

                # ---------- 4. Replace Contacts ----------
                customer.customer_contacts.all().delete()

                c_names   = request.POST.getlist("contact_name[]")
                c_rels    = request.POST.getlist("contact_relationship[]")
                c_mobiles = request.POST.getlist("contact_mobile_number[]")
                c_emails  = request.POST.getlist("contact_email[]")

                for i in range(len(c_names)):
                    if not c_names[i]:
                        continue
                    customer_contacts.objects.create(
                        customer_id=customer,
                        name=c_names[i],
                        relationship=c_rels[i],
                        mobile_number=c_mobiles[i],
                        email=c_emails[i],
                    )

            messages.success(request, "Customer updated successfully.")
            return redirect("branch:customer")

        except Exception as e:
            messages.error(request, f"Error updating customer: {e}")
            return redirect("branch:customer_edit", pk=pk)

    # ---------- GET ----------
    context = {
        "customer": customer,
        "address": address,
        "documents": documents,
        "contacts": contacts,
        "branches": Branch.objects.filter(is_active=1),
        "customer_types": customer_type.objects.filter(is_active=1),
    }
    return render(request, "branch/customer_edit.html", context)

def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    addresses = customer.customer_addresses.all()
    documents = customer.customer_documents.all()
    contacts = customer.customer_contacts.all()

    context = {
        "customer": customer,
        "addresses": addresses,
        "documents": documents,
        "contacts": contacts,
        "documents_count": documents.count(),
        "contacts_count": contacts.count(),
        "addresses_count": addresses.count(),
    }
    return render(request, "branch/customer_details.html", context)




@require_POST
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    name = customer.name
    customer.delete()
    messages.success(request, f"Customer '{name}' deleted successfully.")
    return redirect("branch:customer")



def appointment_list(request):
    appointments = service_apointment.objects.select_related(
        "vehicle_id", "customer_id", "branch_id", "service_adviser"
    ).order_by("-appointment_date", "-appointment_time")

    # Search
    q = request.GET.get("q", "").strip()
    if q:
        appointments = appointments.filter(
            Q(vehicle_id__registration_number__icontains=q)
            | Q(vehicle_id__vin_number__icontains=q)
            | Q(customer_id__name__icontains=q)
            | Q(service_adviser__name__icontains=q)
            | Q(service_type__icontains=q)
        )

    # Filters
    branch_id = request.GET.get("branch_id", "")
    if branch_id:
        appointments = appointments.filter(branch_id_id=branch_id)

    status = request.GET.get("status", "")
    if status:
        appointments = appointments.filter(status=status)

    service_type = request.GET.get("service_type", "")
    if service_type:
        appointments = appointments.filter(service_type=service_type)

    date_from = request.GET.get("date_from", "")
    if date_from:
        appointments = appointments.filter(appointment_date__gte=date_from)

    date_to = request.GET.get("date_to", "")
    if date_to:
        appointments = appointments.filter(appointment_date__lte=date_to)

    paginator = Paginator(appointments, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "page_obj": page_obj,
        "appointments": page_obj.object_list,
        "total_count": appointments.count(),
        "branches": Branch.objects.filter(is_active=1),
        "q": q,
        "selected_branch": branch_id,
        "selected_status": status,
        "selected_type": service_type,
        "date_from": date_from,
        "date_to": date_to,
        "status_choices": ["Pending", "Confirmed", "In Progress", "Completed", "Cancelled"],
        "service_type_choices": ["General Service", "Repair", "Inspection", "Oil Change", "Body Work", "Other"],
    }
    return render(request, "branch/appointment_list.html", context)

def appointment_create(request):
    if request.method == "POST":
        try:
            service_apointment.objects.create(
                vehicle_id_id=request.POST.get("vehicle_id"),
                customer_id_id=request.POST.get("customer_id"),
                branch_id_id=request.POST.get("branch_id"),
                service_adviser_id=request.POST.get("service_adviser"),
                appointment_date=request.POST.get("appointment_date"),
                appointment_time=request.POST.get("appointment_time"),
                service_type=request.POST.get("service_type"),
                customer_complaint=request.POST.get("customer_complaint") or "",
                status=request.POST.get("status", "Pending"),
                created_at=timezone.now().date(),
                updates_at=timezone.now().date(),
            )
            messages.success(request, "Service appointment created successfully.")
            return redirect("branch:appointment_list")
        except Exception as e:
            messages.error(request, f"Error creating appointment: {e}")
            return redirect("branch:appointment_create")

    context = {
        "branches": Branch.objects.filter(is_active=1),
        "customers": Customer.objects.filter(is_active=1),
        "vehicles": vehicle.objects.filter(is_active=1).select_related("customer_id"),
        "advisers": employee.objects.filter(is_active=1),
        "status_choices": ["Pending", "Confirmed", "In Progress", "Completed", "Cancelled"],
        "service_type_choices": ["General Service", "Repair", "Inspection", "Oil Change", "Body Work", "Other"],
    }
    return render(request, "branch/appointment_create.html", context)

def appointment_edit(request, pk):
    appointment = get_object_or_404(service_apointment, pk=pk)

    if request.method == "POST":
        try:
            appointment.vehicle_id_id = request.POST.get("vehicle_id")
            appointment.customer_id_id = request.POST.get("customer_id")
            appointment.branch_id_id = request.POST.get("branch_id")
            appointment.service_adviser_id = request.POST.get("service_adviser")
            appointment.appointment_date = request.POST.get("appointment_date")
            appointment.appointment_time = request.POST.get("appointment_time")
            appointment.service_type = request.POST.get("service_type")
            appointment.customer_complaint = request.POST.get("customer_complaint") or ""
            appointment.status = request.POST.get("status", "Pending")
            appointment.updates_at = timezone.now().date()
            appointment.save()

            messages.success(request, "Appointment updated successfully.")
            return redirect("branch:appointment_list")
        except Exception as e:
            messages.error(request, f"Error updating appointment: {e}")
            return redirect("branch:appointment_edit", pk=pk)

    context = {
        "appointment": appointment,
        "branches": Branch.objects.filter(is_active=1),
        "customers": Customer.objects.filter(is_active=1),
        "vehicles": vehicle.objects.filter(is_active=1).select_related("customer_id"),
        "advisers": employee.objects.filter(is_active=1),
        "status_choices": ["Pending", "Confirmed", "In Progress", "Completed", "Cancelled"],
        "service_type_choices": ["General Service", "Repair", "Inspection", "Oil Change", "Body Work", "Other"],
    }
    return render(request, "branch/appointment_edit.html", context)

def appointment_detail(request, pk):
    appointment = get_object_or_404(
        service_apointment.objects.select_related(
            "vehicle_id", "customer_id", "branch_id", "service_adviser"
        ),
        pk=pk,
    )
    context = {"appointment": appointment}
    return render(request, "branch/appointment_detail.html", context)

@require_POST
def appointment_delete(request, pk):
    appointment = get_object_or_404(service_apointment, pk=pk)
    appointment.delete()
    messages.success(request, "Service appointment deleted successfully.")
    return redirect("branch:appointment_list")



def service_job_list(request):
    jobs = ServiceJob.objects.select_related(
        "technitian_id", "appointment_id"
    ).order_by("-created_at")

    # Search
    q = request.GET.get("q", "").strip()
    if q:
        jobs = jobs.filter(
            Q(job_card_number__icontains=q)
            | Q(technitian_id__name__icontains=q)
            | Q(appointment_id__id__icontains=q)
        )

    # Filters
    technician_id = request.GET.get("technician_id", "")
    if technician_id:
        jobs = jobs.filter(technitian_id_id=technician_id)

    status = request.GET.get("status", "")
    if status in ("1", "2", "3", "4"):
        jobs = jobs.filter(status=int(status))

    priority = request.GET.get("priority", "")
    if priority in ("1", "2", "3"):
        jobs = jobs.filter(priority=int(priority))

    paginator = Paginator(jobs, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "page_obj": page_obj,
        "jobs": page_obj.object_list,
        "total_count": jobs.count(),
        "technicians": employee.objects.filter(is_active=1),
        "q": q,
        "selected_technician": technician_id,
        "selected_status": status,
        "selected_priority": priority,
        "status_choices": [
            (1, "Open"),
            (2, "In Progress"),
            (3, "Completed"),
            (4, "Cancelled"),
        ],
        "priority_choices": [
            (1, "Low"),
            (2, "Medium"),
            (3, "High"),
        ],
    }
    return render(request, "branch/service_job_list.html", context)


def service_job_create(request):
    if request.method == "POST":
        try:
            ServiceJob.objects.create(
                job_card_number=request.POST.get("job_card_number"),
                technitian_id_id=request.POST.get("technitian_id"),
                appointment_id_id=request.POST.get("appointment_id"),
                opening_km=request.POST.get("opening_km") or "",
                closing_km=request.POST.get("closing_km") or "",
                fuel_level=request.POST.get("fuel_level") or "",
                status=int(request.POST.get("status", 1)),
                priority=int(request.POST.get("priority", 2)),
            )
            messages.success(request, "Service job created successfully.")
            return redirect("branch:service_job_list")
        except Exception as e:
            messages.error(request, f"Error creating service job: {e}")
            return redirect("branch:service_job_create")

    context = {
        "technicians": employee.objects.filter(is_active=1),
        "appointments": service_apointment.objects.select_related(
            "vehicle_id", "customer_id"
        ).order_by("-appointment_date")[:200],
        "status_choices": [
            (1, "Open"),
            (2, "In Progress"),
            (3, "Completed"),
            (4, "Cancelled"),
        ],
        "priority_choices": [
            (1, "Low"),
            (2, "Medium"),
            (3, "High"),
        ],
    }
    return render(request, "branch/service_job_create.html", context)


def service_job_edit(request, pk):
    job = get_object_or_404(ServiceJob, pk=pk)

    if request.method == "POST":
        try:
            job.job_card_number = request.POST.get("job_card_number")
            job.technitian_id_id = request.POST.get("technitian_id")
            job.appointment_id_id = request.POST.get("appointment_id")
            job.opening_km = request.POST.get("opening_km") or ""
            job.closing_km = request.POST.get("closing_km") or ""
            job.fuel_level = request.POST.get("fuel_level") or ""
            job.status = int(request.POST.get("status", 1))
            job.priority = int(request.POST.get("priority", 2))
            job.save()

            messages.success(request, "Service job updated successfully.")
            return redirect("branch:service_job_list")
        except Exception as e:
            messages.error(request, f"Error updating service job: {e}")
            return redirect("branch:service_job_edit", pk=pk)

    context = {
        "job": job,
        "technicians": employee.objects.filter(is_active=1),
        "appointments": service_apointment.objects.select_related(
            "vehicle_id", "customer_id"
        ).order_by("-appointment_date")[:200],
        "status_choices": [
            (1, "Open"),
            (2, "In Progress"),
            (3, "Completed"),
            (4, "Cancelled"),
        ],
        "priority_choices": [
            (1, "Low"),
            (2, "Medium"),
            (3, "High"),
        ],
    }
    return render(request, "branch/service_job_edit.html", context)



def service_job_detail(request, pk):
    job = get_object_or_404(
        ServiceJob.objects.select_related(
            "technitian_id",
            "appointment_id",
            "appointment_id__vehicle_id",
            "appointment_id__customer_id",
        ).annotate(amount=Coalesce(Sum(ExpressionWrapper(F("jobs__price") * F("jobs__qty"), output_field=DecimalField(max_digits=12, decimal_places=2))),0,output_field=DecimalField(max_digits=12, decimal_places=2))),
        pk=pk
    )

    if request.method == "POST" and "add_service_items" in request.POST:

        item_ids = request.POST.getlist("item_id[]")
        quantities = request.POST.getlist("qty[]")
        prices = request.POST.getlist("price[]")

        if not (len(item_ids) == len(quantities) == len(prices)):
            messages.error(request, "Invalid item submission.")
            return redirect("branch:service_job_detail", pk=job.pk)

        try:
            with transaction.atomic():

                items_to_create = []

                for item_id, qty, price in zip(
                    item_ids, quantities, prices
                ):
                    # Ignore completely empty rows
                    if not item_id and not qty and not price:
                        continue

                    if not item_id or not qty or not price:
                        raise ValueError(
                            "Please complete all fields for each item."
                        )

                    try:
                        quantity = Decimal(qty)
                        unit_price = Decimal(price)
                    except InvalidOperation:
                        raise ValueError(
                            "Please enter valid quantity and price."
                        )

                    if not quantity.is_finite() or not unit_price.is_finite():
                        raise ValueError("Invalid numeric values.")

                    if quantity <= 0:
                        raise ValueError("Quantity must be greater than zero.")

                    if unit_price < 0:
                        raise ValueError("Price cannot be negative.")

                    if quantity.as_tuple().exponent < -2:
                        raise ValueError(
                            "Quantity can have maximum 2 decimal places."
                        )

                    if unit_price.as_tuple().exponent < -2:
                        raise ValueError(
                            "Price can have maximum 2 decimal places."
                        )

                    stock = StockItems.objects.filter(
                        pk=item_id
                    ).first()

                    if stock is None:
                        raise ValueError("Selected stock item does not exist.")

                    items_to_create.append(
                        servicejobitems(
                            jobcard=job,
                            item=stock,
                            qty=quantity,
                            price=unit_price
                        )
                    )

                if not items_to_create:
                    raise ValueError("Please add at least one item.")

                servicejobitems.objects.bulk_create(items_to_create)

            messages.success(
                request,
                "Service items added successfully!"
            )

        except (ValueError, InvalidOperation) as e:
            messages.error(request, str(e))

        return redirect("branch:service_job_detail", pk=job.pk)

    context = {
        "job": job,
        "stock_items": StockItems.objects.all(),
    }

    return render(
        request,
        "branch/service_job_detail.html",
        context
    )





def service_job_invoice(request, pk):

    job = get_object_or_404(
        ServiceJob.objects.select_related(
            "technitian_id",
            "appointment_id",
            "appointment_id__vehicle_id",
            "appointment_id__customer_id",
            "appointment_id__branch_id",
            "appointment_id__branch_id__dealership_id",
            "appointment_id__service_adviser",
        ).prefetch_related(
            "jobs__item"
        ),
        pk=pk
    )

    # Dealership and branch details
    branch = job.appointment_id.branch_id
    dealership = branch.dealership_id

    # Invoice calculations
    invoice_items = []

    subtotal = Decimal("0.00")
    gst_total = Decimal("0.00")

    for service_item in job.jobs.all():

        quantity = service_item.qty
        price = service_item.price

        # Taxable amount
        taxable_amount = price * quantity

        # GST calculation
        gst_percentage = Decimal(
            str(service_item.item.gstpercentage or 0)
        )

        gst_amount = (
            taxable_amount * gst_percentage / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        # Final line amount
        line_total = taxable_amount + gst_amount

        invoice_items.append({
            "item": service_item,
            "gst_percentage": gst_percentage,
            "taxable_amount": taxable_amount,
            "gst_amount": gst_amount,
            "line_total": line_total,
        })

        subtotal += taxable_amount
        gst_total += gst_amount

    grand_total = subtotal + gst_total

    context = {
        "job": job,
        "branch": branch,
        "dealership": dealership,

        "invoice_items": invoice_items,

        "subtotal": subtotal,
        "gst_total": gst_total,
        "grand_total": grand_total,
    }

    return render(
        request,
        "branch/service_job_invoice.html",
        context
    )


@require_POST
def service_job_delete(request, pk):
    job = get_object_or_404(ServiceJob, pk=pk)
    label = job.job_card_number
    job.delete()
    messages.success(request, f"Service job '{label}' deleted successfully.")
    return redirect("branch:service_job_list")


def create_stock(request):

    if request.method == "POST":

        name = request.POST.get('name')
        price = request.POST.get('price')
        gstpercentage = request.POST.get('gstpercentage')
        unit = request.POST.get('unit')
        description = request.POST.get('description')

        try:
            StockItems.objects.create(
                name=name,
                price=price,
                gstpercentage=gstpercentage,
                unit=unit,
                description=description
            )

            messages.success(request, "Stock item created successfully!")
            return redirect('branch:stock_item_list')

        except Exception as e:
            messages.error(request, f"Error creating stock item: {e}")

    return render(request, "branch/create_stock.html")




def stock_item_list(request):

    q = request.GET.get('q', '')

    items = StockItems.objects.all().order_by('-createdat')

    if q:
        items = items.filter(
            Q(name__icontains=q) |
            Q(unit__icontains=q) |
            Q(description__icontains=q)
        )

    total_count = items.count()

    paginator = Paginator(items, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'items': page_obj,
        'page_obj': page_obj,
        'total_count': total_count,
        'q': q,
    }

    return render(request, 'branch/stock_item_list.html', context)

def edit_stock(request, id):

    item = get_object_or_404(StockItems, id=id)

    if request.method == "POST":

        name = request.POST.get('name', '').strip()
        price = request.POST.get('price')
        gstpercentage = request.POST.get('gstpercentage')
        unit = request.POST.get('unit', '').strip()
        description = request.POST.get('description', '')

        try:
            price = Decimal(price)
            gstpercentage = int(gstpercentage)

            if not name or not unit:
                raise ValueError("Name and unit are required.")

            if price < 0 or not price.is_finite():
                raise ValueError("Invalid price.")

            if not 0 <= gstpercentage <= 100:
                raise ValueError("GST must be between 0 and 100.")

            item.name = name
            item.price = price
            item.gstpercentage = gstpercentage
            item.unit = unit
            item.description = description

            item.save()

            messages.success(request, "Stock item updated successfully!")
            return redirect('branch:stock_item_list')

        except (ValueError, InvalidOperation, TypeError):
            messages.error(request, "Please enter valid stock item details.")

    return render(request, "branch/edit_stock.html", {
        'item': item
    })


def delete_stock(request, id):

    if request.method == "POST":

        item = get_object_or_404(StockItems, id=id)
        item_name = item.name

        item.delete()

        messages.success(
            request,
            f"Stock item '{item_name}' deleted successfully!"
        )

    return redirect('branch:stock_item_list')







