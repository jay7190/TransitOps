from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.db.models import Sum

class Role(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    permissions = models.JSONField(default=list)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def has_permission(self, permission):
        perms = self.permissions or []
        if '*' in perms:
            return True
        if permission in perms:
            return True
        
        # Module-level wildcard check (e.g., 'vehicles.*')
        parts = permission.split('.')
        if len(parts) > 1:
            module_wildcard = f"{parts[0]}.*"
            if module_wildcard in perms:
                return True
        return False

class User(AbstractUser):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    department = models.CharField(max_length=100, blank=True, default='')
    designation = models.CharField(max_length=100, blank=True, default='')
    phone = models.CharField(max_length=30, blank=True, default='')
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def has_permission(self, permission):
        return self.role.has_permission(permission) if self.role else False

    @property
    def name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

class SoftDeleteQuerySet(models.QuerySet):
    def delete(self):
        return super().update(deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()

    def alive(self):
        return self.filter(deleted_at__isnull=True)

class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).alive()

    def all_with_deleted(self):
        return SoftDeleteQuerySet(self.model, using=self._db)

class Vehicle(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'Available', 'Available'
        ON_TRIP = 'On Trip', 'On Trip'
        IN_SHOP = 'In Shop', 'In Shop'
        RETIRED = 'Retired', 'Retired'

    registration_number = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    model = models.CharField(max_length=255)
    type = models.CharField(max_length=255)
    max_load_capacity_kg = models.DecimalField(max_digits=12, decimal_places=2)
    odometer_km = models.DecimalField(max_digits=12, decimal_places=2)
    acquisition_cost = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.AVAILABLE)
    region = models.CharField(max_length=255)
    
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()

    def __str__(self):
        return f"{self.name} ({self.registration_number})"

    @property
    def operational_cost(self):
        fuel_cost = self.fuel_logs.aggregate(total=Sum('total_cost'))['total'] or 0.0
        expense_cost = self.expenses.aggregate(total=Sum('amount'))['total'] or 0.0
        maintenance_cost = self.maintenance_logs.aggregate(total=Sum('cost'))['total'] or 0.0
        return float(fuel_cost) + float(expense_cost) + float(maintenance_cost)

    @property
    def total_revenue(self):
        revenue = self.trips.filter(status='Completed').aggregate(total=Sum('revenue'))['total'] or 0.0
        return float(revenue)

class Driver(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'Available', 'Available'
        ON_TRIP = 'On Trip', 'On Trip'
        OFF_DUTY = 'Off Duty', 'Off Duty'
        SUSPENDED = 'Suspended', 'Suspended'

    name = models.CharField(max_length=255)
    license_number = models.CharField(max_length=255)
    license_category = models.CharField(max_length=255)
    license_expiry_date = models.DateField()
    contact_number = models.CharField(max_length=255)
    safety_score = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    daily_salary = models.DecimalField(max_digits=10, decimal_places=2, default=900.00)
    per_km_rate = models.DecimalField(max_digits=8, decimal_places=2, default=2.50)
    daily_expense_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=450.00)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.AVAILABLE)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='driver_profiles')
    
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()

    def __str__(self):
        return self.name

    @property
    def is_license_expired(self):
        return self.license_expiry_date < timezone.now().date()

    @property
    def days_until_expiry(self):
        delta = self.license_expiry_date - timezone.now().date()
        return delta.days

class Trip(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'Draft', 'Draft'
        DISPATCHED = 'Dispatched', 'Dispatched'
        COMPLETED = 'Completed', 'Completed'
        CANCELLED = 'Cancelled', 'Cancelled'

    source = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='trips')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='trips')
    cargo_weight_kg = models.DecimalField(max_digits=12, decimal_places=2)
    planned_distance_km = models.DecimalField(max_digits=12, decimal_places=2)
    actual_distance_km = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    fuel_consumed_liters = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.DRAFT)
    
    dispatched_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()

    def __str__(self):
        return f"Trip {self.id}: {self.source} -> {self.destination}"

class MaintenanceLog(models.Model):
    class Status(models.TextChoices):
        OPEN = 'Open', 'Open'
        CLOSED = 'Closed', 'Closed'

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='maintenance_logs')
    description = models.TextField()
    cost = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField(blank=True, null=True)
    
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()

    def __str__(self):
        return f"Maintenance {self.id} for {self.vehicle.name}"

class FuelLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='fuel_logs')
    trip = models.ForeignKey(Trip, on_delete=models.SET_NULL, null=True, blank=True, related_name='fuel_logs')
    liters = models.DecimalField(max_digits=10, decimal_places=2)
    cost_per_liter = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    odometer_km = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Fuel Log {self.id} for {self.vehicle.name}"

class Expense(models.Model):
    class Type(models.TextChoices):
        FUEL = 'Fuel', 'Fuel'
        TOLLS = 'Tolls', 'Tolls'
        REPAIRS = 'Repairs', 'Repairs'
        FINES = 'Fines', 'Fines'
        OTHER = 'Other', 'Other'

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='expenses')
    trip = models.ForeignKey(Trip, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
    type = models.CharField(max_length=50, choices=Type.choices, default=Type.OTHER)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField(blank=True, null=True)
    receipt_path = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Expense {self.id} ({self.type}) for {self.vehicle.name}"

class VehicleDocument(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=255)
    file_path = models.FileField(upload_to='vehicle_documents/')
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SoftDeleteManager()

    def __str__(self):
        return f"{self.document_type} for {self.vehicle.name}"

    @property
    def is_expired(self):
        if not self.expiry_date:
            return False
        return self.expiry_date < timezone.now().date()

    @property
    def days_until_expiry(self):
        if not self.expiry_date:
            return None
        delta = self.expiry_date - timezone.now().date()
        return delta.days
