from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from dealership.models import *
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction
from django.views.decorators.http import require_POST


# Create your views here.

def index(request):
    return render(request, "branch/index.html")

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
