from django.shortcuts import render, redirect
from .models import Branch, Dealership

# Create your views here.

def index(request):
    return render(request, "dealership/index.html")

def branches(request):
    br = Branch.objects.filter(is_active=1)
    return render(request, "dealership/branches.html", {"branches":br})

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
        return redirect("dealership:branches")

    dealerships = Dealership.objects.all()
    return render(request, "dealership/branch_create.html", {"dealerships": dealerships})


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
        # Only update password if a new one was provided
        new_password = request.POST.get('password')
        if new_password:
            branch.password = new_password
        branch.save()
        return redirect('dealership:branches')
    dealerships = Dealership.objects.filter(is_active=1)
    return render(request, 'dealership/edit_branch.html', {'branch': branch,'dealerships': dealerships,})
