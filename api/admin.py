from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Role, User, Vehicle, Driver, Trip, MaintenanceLog, FuelLog, Expense, VehicleDocument

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'description', 'created_at')
    search_fields = ('name', 'slug', 'description')
    ordering = ('name',)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_superuser')
    list_filter = ('is_staff', 'is_superuser', 'role')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Profile Info', {'fields': ('role',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Custom Profile Info', {'fields': ('role',)}),
    )

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'name', 'model', 'type', 'status', 'region', 'odometer_km', 'acquisition_cost')
    list_filter = ('status', 'type', 'region')
    search_fields = ('registration_number', 'name', 'model')
    ordering = ('registration_number',)

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('name', 'license_number', 'license_category', 'license_expiry_date', 'status', 'user')
    list_filter = ('status', 'license_category')
    search_fields = ('name', 'license_number', 'contact_number')
    ordering = ('name',)

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('id', 'source', 'destination', 'vehicle', 'driver', 'status', 'revenue', 'dispatched_at')
    list_filter = ('status', 'source', 'destination')
    search_fields = ('source', 'destination', 'vehicle__name', 'driver__name')
    ordering = ('-id',)

@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'status', 'start_date', 'end_date', 'cost')
    list_filter = ('status', 'start_date')
    search_fields = ('vehicle__name', 'description', 'notes')
    ordering = ('-id',)

@admin.register(FuelLog)
class FuelLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'trip', 'liters', 'cost_per_liter', 'total_cost', 'date')
    list_filter = ('date',)
    search_fields = ('vehicle__name', 'trip__id')
    ordering = ('-date',)

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'trip', 'type', 'amount', 'date')
    list_filter = ('type', 'date')
    search_fields = ('vehicle__name', 'description')
    ordering = ('-date',)

@admin.register(VehicleDocument)
class VehicleDocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle', 'document_type', 'expiry_date', 'is_expired')
    list_filter = ('document_type', 'expiry_date')
    search_fields = ('vehicle__name', 'document_type')
    ordering = ('expiry_date',)
