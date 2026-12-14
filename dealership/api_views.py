import json
from datetime import datetime

from django.contrib.auth.hashers import check_password
from django.core import signing
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Customer, service_apointment, employee
from decimal import Decimal

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from .models import Notification

TOKEN_SALT = "customer-api"

TOKEN_MAX_AGE = 60 * 60 * 24 * 30  # 30 din


@csrf_exempt
@require_http_methods(["POST"])
def api_send_email_otp(request):
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    email = (body.get("email") or "").strip().lower()
    if not email or "@" not in email:
        return JsonResponse({"error": "Valid email address zaroori hai"}, status=400)

    # Pehle check karein ki email pehle se registered toh nahi hai
    if Customer.objects.filter(email__iexact=email).exists():
        return JsonResponse(
            {
                "exists": True,
                "error": "Ye email pehle se registered hai. Kripya login karein.",
            },
            status=409,
        )

    otp_code = f"{random.randint(100000, 999999)}"
    cache.set(_otp_cache_key(email), otp_code, timeout=OTP_EXPIRY_SECONDS)
    cache.delete(_verified_cache_key(email))

    try:
        send_mail(
            subject="Your Verification OTP",
            message=f"Aapka verification OTP hai: {otp_code}. Ye 5 minute tak valid hai.",
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception as e:
        return JsonResponse({"error": f"Email send nahi ho paaya: {e}"}, status=500)

    return JsonResponse(
        {
            "exists": False,
            "message": "OTP email par bhej diya gaya hai",
            "expires_in": OTP_EXPIRY_SECONDS,
        },
        status=200,
    )
    
def _customer_from_request(request):
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        data = signing.loads(header[7:], salt=TOKEN_SALT, max_age=TOKEN_MAX_AGE)
    except signing.BadSignature:
        return None
    return (
        Customer.objects.select_related("branch_id")
        .filter(id=data.get("cid"), is_active=1)
        .first()
    )


def _abs_url(request, file_field):
    if file_field:
        return request.build_absolute_uri(file_field.url)
    return None

@csrf_exempt
@require_http_methods(["POST"])
def api_login(request):
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    email = (body.get("email") or "").strip()
    password = body.get("password") or ""

    cust = Customer.objects.filter(email__iexact=email, is_active=1).first()
    if not cust or not cust.password or not check_password(password, cust.password):
        return JsonResponse({"error": "Invalid email or password"}, status=401)

    token = signing.dumps({"cid": cust.id}, salt=TOKEN_SALT)
    return JsonResponse({"token": token, "name": cust.name})

@require_http_methods(["GET"])
def api_home(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    veh = cust.vehicles.filter(is_active=1).order_by("-id").first()

    ins = None
    if veh:
        ins = (
            veh.vehicle_insurances.filter(is_active=1)
            .order_by("-policy_end_date")
            .first()
        )

    appt = (service_apointment.objects.filter(customer_id=cust, appointment_date__gte=timezone.localdate())
        .exclude(status__iexact="completed")
        .exclude(status__iexact="cancelled")
        .order_by("appointment_date", "appointment_time")
        .first()
    )

    data = {
        "user": {
            "name": cust.name,
            "email": cust.email,
            "customer_code": f"SC-{cust.created_at.year}-{cust.id:04d}",
            "photo": _abs_url(request, cust.photo),
        },
        "branch_name": cust.branch_id.name,
        "vehicle": None,
        "insurance": None,
        "next_appointment": None,
    }

    if veh:
        data["vehicle"] = {
            "brand": veh.make,
            "model": veh.model,
            "color": veh.color,
            "number": veh.registration_number,
            "image": _abs_url(request, veh.image),
        }

    if ins:
        data["insurance"] = {
            "start": str(ins.policy_start_date),  # yyyy-MM-dd
            "end": str(ins.policy_end_date),
        }

    if appt:
        when = datetime.combine(appt.appointment_date, appt.appointment_time)
        data["next_appointment"] = {
            "display": when.strftime("%d %b %Y, %I:%M %p"),
        }

    return JsonResponse(data)

@require_http_methods(["GET"])
def api_profile(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    data = {
        "user": {
            "name": cust.name,
            "email": cust.email,
            "customer_code": f"SC-{cust.created_at.year}-{cust.id:04d}",
            "photo": _abs_url(request, cust.photo),
        },
        "branch_name": cust.branch_id.name if cust.branch_id else "",
        "phone_primary": cust.phone_primary,
        "phone_secondary": cust.phone_secondary or "",
        "gender": cust.gender,
        "date_of_birth": str(cust.date_of_birth) if cust.date_of_birth else "",
        "occupation": cust.occupation,
        "company_name": cust.company_name,
        "preferred_language": cust.preferred_language,
        "preferred_contact_method": cust.preferred_contact_method,
    }
    return JsonResponse(data)

@csrf_exempt
@require_http_methods(["POST"])
def api_profile_update(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    name = (request.POST.get("name") or "").strip()
    phone_primary = (request.POST.get("phone_primary") or "").strip()
    phone_secondary = (request.POST.get("phone_secondary") or "").strip()
    occupation = (request.POST.get("occupation") or "").strip()
    company_name = (request.POST.get("company_name") or "").strip()
    preferred_language = (request.POST.get("preferred_language") or "").strip()
    preferred_contact_method = (request.POST.get("preferred_contact_method") or "").strip()

    if not name or not phone_primary:
        return JsonResponse({"error": "Name and primary phone are required"}, status=400)

    cust.name = name
    cust.phone_primary = phone_primary
    cust.phone_secondary = phone_secondary or None
    cust.occupation = occupation
    cust.company_name = company_name
    cust.preferred_language = preferred_language
    cust.preferred_contact_method = preferred_contact_method

    if "photo" in request.FILES:
        cust.photo = request.FILES["photo"]

    cust.save()

    return JsonResponse({
        "message": "Profile updated",
        "user": {
            "name": cust.name,
            "email": cust.email,
            "customer_code": f"SC-{cust.created_at.year}-{cust.id:04d}",
            "photo": _abs_url(request, cust.photo),
        },
        "branch_name": cust.branch_id.name if cust.branch_id else "",
        "phone_primary": cust.phone_primary,
        "phone_secondary": cust.phone_secondary or "",
        "gender": cust.gender,
        "date_of_birth": str(cust.date_of_birth) if cust.date_of_birth else "",
        "occupation": cust.occupation,
        "company_name": cust.company_name,
        "preferred_language": cust.preferred_language,
        "preferred_contact_method": cust.preferred_contact_method,
    })

@require_http_methods(["GET"])
def api_services(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    today = timezone.localdate()
    appointments = (
        service_apointment.objects.filter(customer_id=cust)
        .select_related("vehicle_id", "branch_id", "service_adviser")
        .prefetch_related("service_job")
        .order_by("-appointment_date", "-appointment_time", "-id")
    )

    upcoming = []
    completed = []

    for appt in appointments:
        when = datetime.combine(appt.appointment_date, appt.appointment_time)
        job = appt.service_job.first()
        status_lower = (appt.status or "").strip().lower()

        item = {
            "id": appt.id,
            "service_type": appt.service_type,
            "status": appt.status or "Pending",
            "date": appt.appointment_date.strftime("%d %b %Y"),
            "time": when.strftime("%I:%M %p"),
            "vehicle_number": appt.vehicle_id.registration_number if appt.vehicle_id else "",
            "vehicle_name": (
                f"{appt.vehicle_id.make} {appt.vehicle_id.model}".strip()
                if appt.vehicle_id
                else ""
            ),
            "branch_name": appt.branch_id.name if appt.branch_id else "",
            "adviser_name": appt.service_adviser.name if appt.service_adviser else "",
            "complaint": appt.customer_complaint or "",
            "job_card_number": job.job_card_number if job else "",
        }

        is_completed = (
            status_lower in {"completed", "done", "closed", "cancelled", "canceled"}
            or appt.appointment_date < today
        )

        if is_completed:
            completed.append(item)
        else:
            upcoming.append(item)

    upcoming.sort(key=lambda x: x["id"], reverse=False)

    return JsonResponse({
        "upcoming_count": len(upcoming),
        "completed_count": len(completed),
        "upcoming": upcoming,
        "completed": completed,
    })

@require_http_methods(["GET"])
def api_vehicles(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    vehicles = (
        cust.vehicles.filter(is_active=1)
        .select_related("branch_id")
        .order_by("-id")
    )
    
    vehicle_list = []
    today = timezone.localdate()

    for veh in vehicles:
        ins = (
            veh.vehicle_insurances.filter(is_active=1)
            .order_by("-policy_end_date")
            .first()
        )

        insurance_data = None
        if ins:
            is_expired = ins.policy_end_date < today if getattr(ins, "policy_end_date", None) else False
            insurance_data = {
                "provider_name": getattr(ins, "provider_name", ""),
                "policy_number": getattr(ins, "policy_number", ""),
                "start_date": str(ins.policy_start_date) if getattr(ins, "policy_start_date", None) else "",
                "end_date": str(ins.policy_end_date) if getattr(ins, "policy_end_date", None) else "",
                "is_expired": is_expired,
            }

        vehicle_list.append({
            "id": veh.id,
            "make": veh.make,
            "model": veh.model,
            "variant": veh.variant,
            "full_name": f"{veh.make} {veh.model} {veh.variant}".strip(),
            "registration_number": veh.registration_number,
            "vin_number": veh.vin_number,
            "chassis_number": veh.chassis_number,
            "engine_number": veh.engine_number,
            "fuel_type": veh.fuel_type,
            "transmission_type": veh.transmission_type,
            "color": veh.color,
            "manufacturing_year": veh.manufacturing_year,
            "manufacturer_month": veh.manufacturer_month,
            "registration_date": str(veh.registration_date) if veh.registration_date else "",
            "purchase_date": str(veh.purchase_date) if veh.purchase_date else "",
            "purchase_price": str(veh.purchase_price),
            "odometer_reading": veh.odometer_reading,
            "branch_name": veh.branch_id.name if veh.branch_id else "",
            "image": _abs_url(request, veh.image),
            "insurance": insurance_data,
        })

    return JsonResponse({"vehicles": vehicle_list})
MAX_DAILY_APPOINTMENTS = 15
ACTIVE_STATUSES = ["Scheduled", "Confirmed", "In Progress", "Pending"]

@csrf_exempt
@require_http_methods(["POST"])
def api_book_service(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    vehicle_id = body.get("vehicle_id")
    service_type = (body.get("service_type") or "").strip()
    date_str = (body.get("appointment_date") or "").strip()   # YYYY-MM-DD
    time_str = (body.get("appointment_time") or "").strip()   # HH:MM
    complaint = (body.get("complaint") or "").strip()

    if not vehicle_id or not service_type or not date_str or not time_str:
        return JsonResponse({"error": "All required fields must be filled"}, status=400)

    veh = cust.vehicles.filter(id=vehicle_id, is_active=1).first()
    if not veh:
        return JsonResponse({"error": "Invalid vehicle selected"}, status=404)

    try:
        appt_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        appt_time = datetime.strptime(time_str, "%H:%M").time()
    except ValueError:
        return JsonResponse({"error": "Invalid date or time format"}, status=400)

    target_branch = veh.branch_id or cust.branch_id
    adviser = (
        employee.objects.filter(branch_id=target_branch, is_active=1).first()
        or employee.objects.filter(is_active=1).first()
    )
    if not adviser:
        return JsonResponse({"error": "No service adviser available"}, status=400)

    # 1. Duplicate / already active appointment check
    has_existing_appt = service_apointment.objects.filter(customer_id=cust,status__in=ACTIVE_STATUSES,).exists()

    if has_existing_appt:
        return JsonResponse(
            {
                "error": "Aapka pehle se ek active appointment book hai. Jab tak wo complete na ho, naya appointment book nahi kar sakte."
            },
            status=400,
        )

    # 2. Daily 15 slots limit check
    booked_slots_count = service_apointment.objects.filter(appointment_date=appt_date,).exclude(status__iexact="Cancelled").count()

    if booked_slots_count >= MAX_DAILY_APPOINTMENTS:
        return JsonResponse(
            {
                "error": "Is date ke sabhi 15 slots full hain (slot not empty). Kripya doosri date chunein."
            },
            status=400,
        )

    today = timezone.localdate()

    # 3. Direct "Scheduled" status ke saath save (center pahunchne par "Confirmed" hoga)
    appt = service_apointment.objects.create(
        vehicle_id=veh,
        customer_id=cust,
        branch_id=target_branch,
        service_adviser=adviser,
        appointment_date=appt_date,
        appointment_time=appt_time,
        service_type=service_type,
        customer_complaint=complaint if complaint else "General Service Request",
        status="Scheduled",
        created_at=today,
        updates_at=today,
    )

    return JsonResponse({
        "message": "Appointment scheduled successfully",
        "id": appt.id,
        "status": appt.status,
    }, status=201)

def get_customer_from_token(request):
    return _customer_from_request(request)


@require_GET
def api_notifications(request):
    customer = get_customer_from_token(request)
    if customer is None:
        return JsonResponse({"detail": "Unauthorized"}, status=401)

    qs = Notification.objects.filter(customer=customer)
    unread_count = qs.filter(is_read=False).count()

    data = [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "notif_type": n.notif_type,
            "reference_id": n.reference_id,
            "is_read": n.is_read,
            "created_at": n.created_at.strftime("%d %b %Y, %I:%M %p"),
        }
        for n in qs[:50]
    ]

    return JsonResponse({
        "unread_count": unread_count,
        "notifications": data,
    })

@csrf_exempt
@require_POST
def api_mark_notification_read(request, notif_id):
    customer = get_customer_from_token(request)
    if customer is None:
        return JsonResponse({"detail": "Unauthorized"}, status=401)

    notif = Notification.objects.filter(id=notif_id, customer=customer).first()
    if notif is None:
        return JsonResponse({"detail": "Notification not found"}, status=404)

    notif.is_read = True
    notif.save(update_fields=["is_read"])

    return JsonResponse({
        "status": "ok",
        "id": notif.id,
        "is_read": True,
    })

@require_http_methods(["GET"])
def api_documents(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    today = timezone.localdate()
    docs = []

    # 1. Vehicle documents (user ki gaadiyon ke documents)
    user_vehicles = cust.vehicles.filter(is_active=1)
    veh_docs = (
        vehicle_documents.objects.filter(vehicle_id__in=user_vehicles, is_active=1)
        .select_related("vehicle_id")
        .order_by("-id")
    )

    for d in veh_docs:
        veh = d.vehicle_id
        is_expired = d.expiry_date < today if d.expiry_date else False
        docs.append({
            "id": d.id,
            "source": "vehicle",
            "vehicle_id": veh.id if veh else None,
            "vehicle_number": veh.registration_number if veh else "",
            "vehicle_name": f"{veh.make} {veh.model}".strip() if veh else "",
            "document_type": d.document_type,
            "document_number": d.document_number,
            "file_url": _abs_url(request, d.document_file),
            "issued_date": str(d.issued_date) if d.issued_date else "",
            "expiry_date": str(d.expiry_date) if d.expiry_date else "",
            "is_expired": is_expired,
            "verified": bool(d.verified),
            "verified_by": d.verified_by or "",
            "remarks": d.remarks or "",
            "uploaded_by": d.uploaded_by or "",
        })

    # 2. Customer documents (agar user ke personal docs bhi hain)
    cust_docs = (
        customer_documents.objects.filter(customer_id=cust, is_active=1)
        .order_by("-id")
    )

    for d in cust_docs:
        is_expired = d.expiry_date < today if d.expiry_date else False
        docs.append({
            "id": d.id,
            "source": "customer",
            "vehicle_id": None,
            "vehicle_number": "",
            "vehicle_name": "Customer Document",
            "document_type": d.document_type,
            "document_number": d.document_number,
            "file_url": _abs_url(request, d.document_file),
            "issued_date": str(d.issued_date) if d.issued_date else "",
            "expiry_date": str(d.expiry_date) if d.expiry_date else "",
            "is_expired": is_expired,
            "verified": bool(d.verified),
            "verified_by": d.verified_by or "",
            "remarks": d.remarks or "",
            "uploaded_by": d.uploaded_by or "",
        })

    return JsonResponse({
        "count": len(docs),
        "documents": docs,
    })

@csrf_exempt
@require_http_methods(["POST"])
def api_document_upload(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    source = (request.POST.get("source") or "vehicle").strip().lower()
    doc_type = (request.POST.get("document_type") or "").strip()
    doc_number = (request.POST.get("document_number") or "").strip()
    issued_str = (request.POST.get("issued_date") or "").strip()   # YYYY-MM-DD
    expiry_str = (request.POST.get("expiry_date") or "").strip()   # YYYY-MM-DD
    remarks = (request.POST.get("remarks") or "").strip()
    vehicle_id_raw = (request.POST.get("vehicle_id") or "").strip()
    uploaded_file = request.FILES.get("document_file")

    if not doc_type or not doc_number or not issued_str or not expiry_str:
        return JsonResponse(
            {"error": "document_type, document_number, issued_date, and expiry_date are required"},
            status=400,
        )

    try:
        issued_date = datetime.strptime(issued_str, "%Y-%m-%d").date()
        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"error": "Dates must be in YYYY-MM-DD format"}, status=400)

    if source == "customer":
        doc = customer_documents.objects.create(
            customer_id=cust,
            document_type=doc_type,
            document_number=doc_number,
            document_file=uploaded_file,
            issued_date=issued_date,
            expiry_date=expiry_date,
            verified=False,
            remarks=remarks or None,
            uploaded_by=f"Customer: {cust.name}",
            is_active=1,
        )
        return JsonResponse({
            "message": "Customer document uploaded successfully",
            "id": doc.id,
            "source": "customer",
            "file_url": _abs_url(request, doc.document_file),
        }, status=201)

    # Default: vehicle document
    veh = None
    if vehicle_id_raw:
        veh = cust.vehicles.filter(id=vehicle_id_raw, is_active=1).first()
    else:
        veh = cust.vehicles.filter(is_active=1).order_by("-id").first()

    if not veh:
        return JsonResponse({"error": "Valid active vehicle not found"}, status=404)

    doc = vehicle_documents.objects.create(
        vehicle_id=veh,
        document_type=doc_type,
        document_number=doc_number,
        document_file=uploaded_file,
        issued_date=issued_date,
        expiry_date=expiry_date,
        verified=False,
        remarks=remarks or None,
        uploaded_by=f"Customer: {cust.name}",
        is_active=1,
    )

    return JsonResponse({
        "message": "Vehicle document uploaded successfully",
        "id": doc.id,
        "source": "vehicle",
        "vehicle_id": veh.id,
        "file_url": _abs_url(request, doc.document_file),
    }, status=201)

def _build_bill_payload(job):
    appt = job.appointment_id
    veh = appt.vehicle_id if appt else None
    job_items = servicejobitems.objects.filter(service_job_id=job).select_related("stock_item_id")

    items_list = []
    subtotal = Decimal("0.00")
    total_gst = Decimal("0.00")

    for ji in job_items:
        stock = ji.stock_item_id
        qty = Decimal(str(ji.qty or 0))
        price = Decimal(str(ji.price or 0))
        gst_pct = Decimal(str(ji.gstpercentage or (stock.gst_rate if stock and stock.gst_rate else 0)))

        line_amount = (price * qty).quantize(Decimal("0.01"))
        line_gst = ((line_amount * gst_pct) / Decimal("100")).quantize(Decimal("0.01"))
        line_total = (line_amount + line_gst).quantize(Decimal("0.01"))

        subtotal += line_amount
        total_gst += line_gst

        items_list.append({
            "id": ji.id,
            "item_name": stock.item_name if stock else "Service Item",
            "item_code": stock.item_code if stock else "",
            "qty": float(qty),
            "price": float(price),
            "gst_percentage": float(gst_pct),
            "amount": float(line_amount),
            "gst_amount": float(line_gst),
            "total_price": float(line_total),
        })

    grand_total = (subtotal + total_gst).quantize(Decimal("0.01"))

    return {
        "job_id": job.id,
        "bill_number": f"BILL-{job.job_card_number}",
        "job_card_number": job.job_card_number,
        "service_type": appt.service_type if appt else "Service",
        "job_status": job.status or "",
        "date": str(appt.appointment_date) if appt and appt.appointment_date else "",
        "vehicle_number": veh.registration_number if veh else "",
        "vehicle_name": f"{veh.make} {veh.model}".strip() if veh else "",
        "branch_name": job.branch_id.branch_name if job.branch_id else "",
        "subtotal": float(subtotal),
        "gst_amount": float(total_gst),
        "total_amount": float(grand_total),
        "items": items_list,
    }

@require_http_methods(["GET"])
def api_bills(request):
    cust = _customer_from_request(request)
    if not cust:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    user_vehicles = cust.vehicles.filter(is_active=1)
    jobs = (
        ServiceJob.objects.filter(
            appointment_id__vehicle_id__in=user_vehicles,
            jobs__isnull=False,
        )
        .select_related("appointment_id", "appointment_id__vehicle_id", "branch_id")
        .distinct()
        .order_by("-id")
    )

    bills = [_build_bill_payload(job) for job in jobs]
    return JsonResponse({
        "count": len(bills),
        "bills": bills,
    })

@csrf_exempt
@require_http_methods(["POST"])
def api_generate_bill(request, job_id):
    job = (ServiceJob.objects.filter(id=job_id)
        .select_related("appointment_id", "appointment_id__vehicle_id", "appointment_id__vehicle_id__customer_id")
        .first()
    )
    if not job:
        return JsonResponse({"error": "Service job not found"}, status=404)

    bill_data = _build_bill_payload(job)
    if not bill_data["items"]:
        return JsonResponse({"error": "No service items added to generate bill"}, status=400)

    # Job status ko Completed / Billed update karein agar pehle se nahi hai
    if (job.status or "").lower() != "completed":
        job.status = "Completed"
        job.save(update_fields=["status"])

    appt = job.appointment_id
    veh = appt.vehicle_id if appt else None
    cust = veh.customer_id if veh else None

    if cust:
        create_customer_notification(
            customer=cust,
            title="Service Bill Generated",
            message=f"Bill {bill_data['bill_number']} of ₹{bill_data['total_amount']:.2f} is ready for {bill_data['vehicle_number']}.",
            notif_type="billing",
            reference_id=job.id,
        )

    return JsonResponse({
        "message": "Bill generated and notification sent",
        "bill": bill_data,
    })