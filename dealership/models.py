from django.db import models
from decimal import Decimal
from django.db import models

# Create your models here.

class Dealership(models.Model):
    name=models.CharField(max_length=255)
    legal_name=models.CharField(max_length=255)
    gst_number=models.CharField(max_length=255, null=True, blank=True)
    pan_number=models.CharField(max_length=2555, null=True, blank=True)
    phone=models.CharField(max_length=255)
    email=models.CharField(max_length=255)
    website=models.URLField(null=True, blank=True)
    address=models.TextField()
    city=models.CharField(max_length=255)
    state=models.CharField(max_length=255)
    pincode=models.CharField(max_length=255)
    logo=models.ImageField(upload_to="dealership/logos", null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    password=models.CharField(max_length=255, default=1234)

    def __str__(self):
        return self.name


class Branch(models.Model):
    dealership_id=models.ForeignKey(Dealership, on_delete=models.CASCADE, related_name="branches")
    name=models.CharField(max_length=255)
    branch_code=models.CharField(max_length=255)
    phone=models.CharField(max_length=255)
    email=models.CharField(max_length=255)
    address=models.TextField()
    city=models.CharField(max_length=255)
    state=models.CharField(max_length=255)
    pincode=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    password=models.CharField(max_length=255, default=123)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
            return self.name


class department(models.Model):
    branch_id=models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="departments")
    name=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class employee(models.Model):
    branch_id=models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="employees")
    department_id=models.ForeignKey(department, on_delete=models.CASCADE, related_name="employees")
    name=models.CharField(max_length=255)
    gender=models.CharField(max_length=255)
    date_of_birth=models.DateField()
    phone_primary=models.CharField(max_length=255)
    phone_secondary=models.CharField(max_length=255, null=True, blank=True)
    email=models.CharField(max_length=255)
    designation=models.CharField(max_length=255)
    under_supervisor=models.CharField(max_length=255, null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class customer_type(models.Model):
    name=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Customer(models.Model):
    branch_id=models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="customers")
    name=models.CharField(max_length=255)
    gender=models.CharField(max_length=255)
    date_of_birth=models.DateField()
    phone_primary=models.CharField(max_length=255)
    phone_secondary=models.CharField(max_length=255, null=True, blank=True)
    email=models.CharField(max_length=255)
    occupation=models.CharField(max_length=255)
    company_name=models.CharField(max_length=255)
    customer_type=models.CharField(max_length=255)
    source=models.CharField(max_length=255)
    preferred_contact_method=models.CharField(max_length=255)
    preferred_language=models.CharField(max_length=255)
    assigned_salesperson=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

     # ... purane fields same ...
    photo = models.ImageField(upload_to="customer/photos", null=True, blank=True)
    password = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name

class customer_address(models.Model):
    customer_id=models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="customer_addresses")
    address_type=models.CharField(max_length=255)
    address_line1=models.CharField(max_length=255)
    address_line2=models.CharField(max_length=255, null=True, blank=True)
    landmark=models.CharField(max_length=255, null=True, blank=True)
    city=models.CharField(max_length=255)
    district=models.CharField(max_length=255)
    state=models.CharField(max_length=255)
    pincode=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.address_line1

class customer_contacts(models.Model):
    customer_id=models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="customer_contacts")
    name=models.CharField(max_length=255)
    relationship=models.CharField(max_length=255)
    mobile_number=models.CharField(max_length=255)
    email=models.CharField(max_length=255)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class customer_documents(models.Model):
    customer_id=models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="customer_documents")
    document_type=models.CharField(max_length=255)
    document_number=models.CharField(max_length=255)
    document_file=models.FileField(upload_to="customer/documents", null=True, blank=True)
    issued_date=models.DateField()
    expiry_date=models.DateField()
    verified=models.BooleanField(default=False)
    verified_by=models.CharField(max_length=255, null=True, blank=True)
    verified_at=models.DateTimeField(null=True, blank=True)
    remarks=models.TextField(null=True, blank=True)
    uploaded_by=models.CharField(max_length=255, null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.document_type

class vehicle(models.Model):
    customer_id=models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="vehicles")
    branch_id=models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="vehicles")
    vin_number=models.CharField(max_length=255, unique=True)
    registration_number=models.CharField(max_length=255, unique=True) #ye hai
    chassis_number=models.CharField(max_length=255, unique=True)
    engine_number=models.CharField(max_length=255, unique=True)
    registration_date=models.DateField()
    make=models.CharField(max_length=255)
    model=models.CharField(max_length=255)
    variant=models.CharField(max_length=255)
    fuel_type=models.CharField(max_length=255)
    transmission_type=models.CharField(max_length=255)
    color=models.CharField(max_length=255)
    manufacturing_year=models.IntegerField()
    manufacturer_month=models.IntegerField()
    purchase_date=models.DateField()
    purchase_price=models.DecimalField(max_digits=10, decimal_places=2)
    odometer_reading=models.IntegerField()
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    # ... purane fields same ...
    image = models.ImageField(upload_to="vehicle/images", null=True, blank=True)

    def __str__(self):
        return self.make + " " + self.model

class vehicle_insurance(models.Model):
    vehicle_id=models.ForeignKey(vehicle, on_delete=models.CASCADE, related_name="vehicle_insurances")
    provider_name=models.CharField(max_length=255)
    policy_number=models.CharField(max_length=255)
    policy_type=models.CharField(max_length=255)
    policy_start_date=models.DateField()
    policy_end_date=models.DateField()
    premium_amount=models.DecimalField(max_digits=10, decimal_places=2)
    insured_amount=models.DecimalField(max_digits=10, decimal_places=2)
    agent_name=models.CharField(max_length=255)
    agent_contact=models.CharField(max_length=255)
    agent_email=models.CharField(max_length=255)
    document_file=models.FileField(upload_to="vehicle/insurance/documents", null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.policy_number

class vehicle_warenty(models.Model):
    vehicle_id=models.ForeignKey(vehicle, on_delete=models.CASCADE, related_name="vehicle_warranties")
    warranty_provider=models.CharField(max_length=255)
    warranty_type=models.CharField(max_length=255)
    warranty_start_date=models.DateField()
    warranty_end_date=models.DateField()
    kilometer_limit=models.IntegerField()
    warranty_terms=models.TextField()
    document_file=models.FileField(upload_to="vehicle/warranty/documents", null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.warranty_provider


class vehicle_documents(models.Model):
    vehicle_id=models.ForeignKey(vehicle, on_delete=models.CASCADE, related_name="vehicle_documents")
    document_type=models.CharField(max_length=255)
    document_number=models.CharField(max_length=255)
    document_file=models.FileField(upload_to="vehicle/documents", null=True, blank=True)
    issued_date=models.DateField()
    expiry_date=models.DateField()
    verified=models.BooleanField(default=False)
    verified_by=models.CharField(max_length=255, null=True, blank=True)
    verified_at=models.DateTimeField(null=True, blank=True)
    remarks=models.TextField(null=True, blank=True)
    uploaded_by=models.CharField(max_length=255, null=True, blank=True)
    is_active=models.IntegerField(default=1)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.document_type


class service_apointment(models.Model):
    vehicle_id=models.ForeignKey(vehicle, on_delete=models.CASCADE, related_name="appointment_jobs")
    customer_id=models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="appointment_jobs")
    branch_id=models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="appointment_jobs")
    service_adviser=models.ForeignKey(employee, on_delete=models.CASCADE, related_name="appointment_jobs")
    appointment_date=models.DateField()
    appointment_time=models.TimeField()
    service_type=models.CharField(max_length=255)   
    customer_complaint=models.TextField()
    status=models.CharField(max_length=255)
    created_at=models.DateField()
    updates_at=models.DateField()


class ServiceJob(models.Model):
    job_card_number = models.CharField(max_length=255, unique=True)
    technitian_id=models.ForeignKey(employee, on_delete=models.CASCADE, related_name="service_jobs")
    appointment_id=models.ForeignKey(service_apointment, on_delete=models.CASCADE, related_name="service_job")
    opening_km=models.CharField(max_length=255)
    closing_km=models.CharField(max_length=255)
    fuel_level=models.CharField(max_length=255)
    status=models.IntegerField()
    priority=models.IntegerField()
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)


class StockItems(models.Model):
    name=models.CharField(max_length=255)
    price=models.DecimalField(max_digits=10, decimal_places=2)
    gstpercentage=models.IntegerField()
    unit=models.CharField(max_length=255)
    description=models.TextField(null=True)
    createdat=models.DateTimeField(auto_now_add=True)
    updatedat=models.DateTimeField(auto_now=True)
    itemtype=models.CharField(max_length=255, default="goods")

    @property
    def gst_amount(self):
        return self.price * Decimal(self.gstpercentage) / Decimal('100')

    @property
    def total_price(self):
        return self.price + self.gst_amount

class stockInventory(models.Model):
    itemid=models.ForeignKey(StockItems, on_delete=models.CASCADE, related_name="stockitems")
    availablestock=models.DecimalField(max_digits=10, decimal_places=2)
    updatedat=models.DateTimeField(auto_now=True)

class servicejobitems(models.Model):
    jobcard=models.ForeignKey(ServiceJob, on_delete=models.CASCADE, related_name="jobs")
    item=models.ForeignKey(StockItems, on_delete=models.CASCADE, related_name="items")
    qty=models.DecimalField(max_digits=10, decimal_places=2)
    price=models.DecimalField(max_digits=10, decimal_places=2)
    created_at=models.DateTimeField(auto_now_add=True)
    @property
    def amount(self):
        return self.price * self.qty

# Notification

class Notification(models.Model):
    NOTIF_TYPES = [
        ("appointment", "Service Appointment"),
        ("service_job", "Service Job"),
        ("billing", "Service Bill"),
        ("insurance", "Insurance Expiry"),
        ("warranty", "Warranty Expiry"),
        ("document", "Document Alert"),
        ("general", "General"),
    ]

    customer = models.ForeignKey(Customer,on_delete=models.CASCADE,related_name="notifications",)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notif_type = models.CharField(max_length=50, choices=NOTIF_TYPES, default="general")
    reference_id = models.IntegerField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer.name} - {self.title}"


def create_customer_notification(customer, title, message, notif_type="general", reference_id=None):
    if customer is None:
        return None

    already_exists = Notification.objects.filter(customer=customer,title=title,notif_type=notif_type,reference_id=reference_id,).exists()
    if already_exists:
        return None

    return Notification.objects.create(
        customer=customer,
        title=title,
        message=message,
        notif_type=notif_type,
        reference_id=reference_id,
    )

