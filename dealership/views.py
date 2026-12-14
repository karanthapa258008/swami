from django.shortcuts import render, redirect
from .models import Branch, Dealership
from django.contrib import messages
from functools import wraps

# Create your views here.

def dealership_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        dealership_id = request.session.get("dealership_id")

        if not dealership_id:
            messages.error(request, "Please log in to continue.")
            return redirect("dealership:dealerauth")

        dealership = Dealership.objects.filter(id=dealership_id).first()
        if not dealership:
            request.session.flush()
            messages.error(request, "Session expired. Please log in again.")
            return redirect("dealership:dealerauth")

        if not dealership.is_active:
            request.session.flush()
            return redirect("dealership:deactivatedac")

        request.dealership = dealership

        return view_func(request, *args, **kwargs)

    return wrapper

def login_dealership(request):
    if request.method=="POST":
        email=request.POST.get("email")
        password=request.POST.get("password")
        dealership=Dealership.objects.filter(email=email, password=password).first()
        if dealership:
            if dealership.is_active == 0:
                return redirect("dealership:deactivatedac")
            elif dealership.email == email and dealership.password == password:
                request.session["dealership_id"]=dealership.id
                return redirect('dealership:home')
            else: 
                messages.error(request, "Invalid Email or Password")
        else: 
            messages.error(request, "Invalid Email or Password")
    return render(request, "dealership/login.html")

def account_deactivated(request):
    return render(request, "dealership/account_deactivated.html")


@dealership_login_required
def index(request):
    return render(request, "dealership/index.html")

@dealership_login_required
def branches(request):
    br = Branch.objects.filter(is_active=1)
    return render(request, "dealership/branches.html", {"branches":br})

@dealership_login_required
def branch_create(request):
    if request.method == "POST":
        Branch.objects.create(
            dealership_id_id=request.POST["dealership_id"],
            name=request.POST["name"],
            branch_code=request.POST["branch_code"],
            phone=request.POST["phone"],
            email=request.POST["email"],
            address=request.POST["address"],
            city=request.POST["city"],
            state=request.POST["state"],
            pincode=request.POST["pincode"],
            is_active=request.POST["is_active"],
            password=request.POST["password"]
        )
        messages.success(request, "Branch Created Successfully.")
        return redirect("dealership:branches")

    dealerships = Dealership.objects.all()
    return render(request, "dealership/branch_create.html", {"dealerships": dealerships})


@dealership_login_required
def edit_branch(request, id):
    branch = Branch.objects.filter(id=id).first()
    if request.method == 'POST':
        branch.dealership_id = Dealership.objects.get(id=request.POST.get('dealership_id'))
        branch.name = request.POST.get('name')
        branch.branch_code = request.POST.get('branch_code')
        branch.phone = request.POST.get('phone')
        branch.email = request.POST.get('email')
        branch.address = request.POST.get('address')
        branch.city = request.POST.get('city')
        branch.state = request.POST.get('state')
        branch.pincode = request.POST.get('pincode')
        branch.is_active = int(request.POST.get('is_active', 1))
        new_password = request.POST.get('password')
        if new_password:
            branch.password = new_password
        branch.save()
        messages.success(request, "Branch Editted Successfully.")
        return redirect('dealership:branches')
    dealerships = Dealership.objects.filter(is_active=1)
    return render(request, 'dealership/edit_branch.html', {'branch': branch,'dealerships': dealerships,})


@dealership_login_required
def delete_branch(request, id):
    Dealership.objects.filter(id=id).delete()
    return redirect('dealership:branches')

def logout_dealership(request):
    if "dealership_id" in request.session:
        del request.session["dealership_id"]    
        messages.success(request, "You have been logged out successfully.")
    return redirect("dealership:dealerauth")



# Android Functions