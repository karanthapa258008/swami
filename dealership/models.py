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

