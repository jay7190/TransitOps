from rest_framework import serializers
from .models import Role, User, Vehicle, Driver, Trip, MaintenanceLog, FuelLog, Expense, VehicleDocument

class RoleSerializer(serializers.ModelSerializer):
    users_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Role
        fields = ['id', 'name', 'slug', 'permissions', 'description', 'users_count', 'created_at', 'updated_at']

class UserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(), source='role', write_only=True, required=False, allow_null=True
    )
    name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'name', 'role', 'role_id',
            'department', 'designation', 'phone', 'monthly_salary',
            'created_at', 'updated_at'
        ]

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        # Match laravel format where role_id is returned as an integer or null in list/detail
        rep['role_id'] = instance.role_id
        if 'monthly_salary' in rep and rep['monthly_salary'] is not None:
            rep['monthly_salary'] = float(rep['monthly_salary'])
        # Support driver property if loaded (omit nested user to avoid circular recursion)
        if not self.context.get('omit_driver') and hasattr(instance, 'driver_profiles') and instance.driver_profiles.exists():
            rep['driver'] = DriverSerializer(
                instance.driver_profiles.first(),
                context={**self.context, 'omit_user': True},
            ).data
        else:
            rep['driver'] = None
        return rep

class VehicleSerializer(serializers.ModelSerializer):
    operational_cost = serializers.SerializerMethodField(required=False)
    total_revenue = serializers.SerializerMethodField(required=False)
    trips_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Vehicle
        fields = [
            'id', 'registration_number', 'name', 'model', 'type', 
            'max_load_capacity_kg', 'odometer_km', 'acquisition_cost', 
            'status', 'region', 'operational_cost', 'total_revenue', 
            'trips_count', 'created_at', 'updated_at'
        ]

    def get_operational_cost(self, obj):
        # Only return in show action or if explicitly required
        return obj.operational_cost

    def get_total_revenue(self, obj):
        return obj.total_revenue

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        # Cast Decimal fields to floats for JSON compatibility with Vue front-end
        for field in ['max_load_capacity_kg', 'odometer_km', 'acquisition_cost']:
            if field in rep and rep[field] is not None:
                rep[field] = float(rep[field])
        return rep

class DriverSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='user', write_only=True, required=False, allow_null=True
    )
    is_license_expired = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = Driver
        fields = [
            'id', 'name', 'license_number', 'license_category', 'license_expiry_date', 
            'contact_number', 'safety_score', 'daily_salary', 'per_km_rate',
            'daily_expense_allowance', 'status', 'user', 'user_id', 
            'is_license_expired', 'days_until_expiry', 'created_at', 'updated_at'
        ]

    def get_user(self, obj):
        if self.context.get('omit_user') or not obj.user:
            return None
        return UserSerializer(obj.user, context={**self.context, 'omit_driver': True}).data

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['user_id'] = instance.user_id
        for field in ['safety_score', 'daily_salary', 'per_km_rate', 'daily_expense_allowance']:
            if field in rep and rep[field] is not None:
                rep[field] = float(rep[field])
        return rep

class TripSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle'
    )
    driver = DriverSerializer(read_only=True)
    driver_id = serializers.PrimaryKeyRelatedField(
        queryset=Driver.objects.all(), source='driver'
    )

    class Meta:
        model = Trip
        fields = [
            'id', 'source', 'destination', 'vehicle', 'vehicle_id', 'driver', 'driver_id', 
            'cargo_weight_kg', 'planned_distance_km', 'actual_distance_km', 
            'fuel_consumed_liters', 'revenue', 'status', 
            'dispatched_at', 'completed_at', 'cancelled_at', 'created_at', 'updated_at'
        ]

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['vehicle_id'] = instance.vehicle_id
        rep['driver_id'] = instance.driver_id
        for field in ['cargo_weight_kg', 'planned_distance_km', 'actual_distance_km', 'fuel_consumed_liters', 'revenue']:
            if field in rep and rep[field] is not None:
                rep[field] = float(rep[field])
        return rep

class MaintenanceLogSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle'
    )

    class Meta:
        model = MaintenanceLog
        fields = ['id', 'vehicle', 'vehicle_id', 'description', 'cost', 'start_date', 'end_date', 'status', 'notes', 'created_at', 'updated_at']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['vehicle_id'] = instance.vehicle_id
        if 'cost' in rep and rep['cost'] is not None:
            rep['cost'] = float(rep['cost'])
        return rep

class FuelLogSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle'
    )
    trip = TripSerializer(read_only=True)
    trip_id = serializers.PrimaryKeyRelatedField(
        queryset=Trip.objects.all(), source='trip', required=False, allow_null=True
    )

    class Meta:
        model = FuelLog
        fields = ['id', 'vehicle', 'vehicle_id', 'trip', 'trip_id', 'liters', 'cost_per_liter', 'total_cost', 'date', 'odometer_km', 'created_at', 'updated_at']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['vehicle_id'] = instance.vehicle_id
        rep['trip_id'] = instance.trip_id
        for field in ['liters', 'cost_per_liter', 'total_cost', 'odometer_km']:
            if field in rep and rep[field] is not None:
                rep[field] = float(rep[field])
        return rep

class ExpenseSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle'
    )
    trip = TripSerializer(read_only=True)
    trip_id = serializers.PrimaryKeyRelatedField(
        queryset=Trip.objects.all(), source='trip', required=False, allow_null=True
    )

    class Meta:
        model = Expense
        fields = ['id', 'vehicle', 'vehicle_id', 'trip', 'trip_id', 'type', 'amount', 'date', 'description', 'receipt_path', 'created_at', 'updated_at']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['vehicle_id'] = instance.vehicle_id
        rep['trip_id'] = instance.trip_id
        if 'amount' in rep and rep['amount'] is not None:
            rep['amount'] = float(rep['amount'])
        return rep

class VehicleDocumentSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle'
    )
    download_url = serializers.SerializerMethodField()
    is_expired = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = VehicleDocument
        fields = ['id', 'vehicle', 'vehicle_id', 'document_type', 'file_path', 'issue_date', 'expiry_date', 'is_expired', 'days_until_expiry', 'download_url', 'created_at', 'updated_at']

    def get_download_url(self, obj):
        # We can construct the download URL matching the laravel format
        return f"/api/vehicle-documents/{obj.id}/download"

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['vehicle_id'] = instance.vehicle_id
        return rep
