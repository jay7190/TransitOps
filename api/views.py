import csv
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, StreamingHttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate

from .models import Role, User, Vehicle, Driver, Trip, MaintenanceLog, FuelLog, Expense, VehicleDocument
from .serializers import (
    RoleSerializer, UserSerializer, VehicleSerializer, DriverSerializer, 
    TripSerializer, MaintenanceLogSerializer, FuelLogSerializer, 
    ExpenseSerializer, VehicleDocumentSerializer
)
from .permissions import HasRolePermission
from .services import ReportAggregationService, AITripEstimatorService

# ── Custom Pagination ──
class LaravelPagination(PageNumberPagination):
    page_size_query_param = 'per_page'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'data': data,
            'meta': {
                'current_page': self.page.number,
                'last_page': self.page.paginator.num_pages,
                'per_page': self.page.paginator.per_page,
                'total': self.page.paginator.count,
            }
        })

# ── Helper for Query Filtering ──
def apply_query_params(queryset, request, search_fields=None, filter_fields=None, date_field='created_at'):
    if filter_fields:
        for field in filter_fields:
            val = request.query_params.get(field)
            if val is not None and val != '':
                # Support boolean casts if needed
                if val.lower() == 'true':
                    val = True
                elif val.lower() == 'false':
                    val = False
                queryset = queryset.filter(**{field: val})
                
    start_date = request.query_params.get('start_date')
    if start_date:
        queryset = queryset.filter(**{f"{date_field}__gte": start_date})
        
    end_date = request.query_params.get('end_date')
    if end_date:
        queryset = queryset.filter(**{f"{date_field}__lte": end_date})
        
    search = request.query_params.get('search')
    if search and search_fields:
        q_obj = Q()
        for field in search_fields:
            q_obj |= Q(**{f"{field}__icontains": search})
        queryset = queryset.filter(q_obj)
        
    sort_by = request.query_params.get('sort_by', date_field)
    sort_dir = request.query_params.get('sort_dir', 'desc')
    
    # Map created_at to id for safety if created_at doesn't exist
    if sort_by == 'created_at':
        sort_by = 'id'
        
    prefix = '-' if sort_dir == 'desc' else ''
    try:
        queryset = queryset.order_by(f"{prefix}{sort_by}")
    except:
        queryset = queryset.order_by(f"{prefix}id")
        
    return queryset

# ── Auth Endpoints ──
class RegisterView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        email = data.get('email')
        password = data.get('password')
        name = data.get('name', '')
        role_id = data.get('role_id')

        if not email or not password:
            return Response({'error': 'Email and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            return Response({'email': ['The email has already been taken.']}, status=status.HTTP_400_BAD_REQUEST)

        # Split name into first and last name for Django compatibility
        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role_id=role_id
        )

        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            'message': 'User registered successfully.',
            'user': UserSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)

class LoginView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({'error': 'Email and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=email, password=password)
        if not user:
            return Response({'email': ['The provided credentials are incorrect.']}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        # Revoke existing tokens for single session management
        Token.objects.filter(user=user).delete()

        token = Token.objects.create(user=user)

        return Response({
            'message': 'Login successful.',
            'user': UserSerializer(user).data,
            'token': token.key
        })

class LogoutView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.auth.delete()
        return Response({'message': 'Logged out successfully.'})

class MeView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'user': UserSerializer(request.user).data})

# ── Dashboard Endpoint ──
class DashboardView(views.APIView):
    permission_classes = [IsAuthenticated, HasRolePermission]
    permission_module = 'dashboard'
    action = 'view' # for permission check mapping

    def get(self, request):
        filters = {
            'type': request.query_params.get('type'),
            'region': request.query_params.get('region'),
            'status': request.query_params.get('status'),
        }
        report_service = ReportAggregationService()
        kpis = report_service.get_dashboard_kpis(filters)
        return Response({
            'message': 'Dashboard KPIs retrieved successfully.',
            'data': kpis
        })

# ── Model ViewSets ──
class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(qs, self.request, search_fields=['name', 'description'])

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().select_related('role')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(qs, self.request, search_fields=['username', 'email', 'first_name', 'last_name'], filter_fields=['role_id'])

    def perform_create(self, serializer):
        # Save password hashing
        password = self.request.data.get('password')
        email = self.request.data.get('email')
        name = self.request.data.get('name', '')
        
        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        user = serializer.save(username=email, first_name=first_name, last_name=last_name)
        if password:
            user.set_password(password)
            user.save()

    def perform_update(self, serializer):
        password = self.request.data.get('password')
        name = self.request.data.get('name', '')
        email = self.request.data.get('email')
        
        update_kwargs = {}
        if email:
            update_kwargs['username'] = email
        if name:
            name_parts = name.split(' ', 1)
            update_kwargs['first_name'] = name_parts[0]
            update_kwargs['last_name'] = name_parts[1] if len(name_parts) > 1 else ''

        user = serializer.save(**update_kwargs)
        if password:
            user.set_password(password)
            user.save()

class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(
            qs, self.request, 
            search_fields=['name', 'registration_number', 'model', 'type'],
            filter_fields=['status', 'region']
        )

class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all().select_related('user')
    serializer_class = DriverSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        dispatchable = self.request.query_params.get('dispatchable')
        if str(dispatchable) in ('1', 'true', 'True'):
            qs = qs.filter(
                status=Driver.Status.AVAILABLE,
                license_expiry_date__gte=timezone.now().date(),
            )
        return apply_query_params(
            qs, self.request, 
            search_fields=['name', 'license_number', 'contact_number'],
            filter_fields=['status']
        )

class TripViewSet(viewsets.ModelViewSet):
    queryset = Trip.objects.all().select_related('vehicle', 'driver')
    serializer_class = TripSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        
        # Limit to own trips for drivers
        if user.role and user.role.slug == 'driver':
            driver = Driver.objects.filter(user=user).first()
            if driver:
                qs = qs.filter(driver=driver)
            else:
                qs = qs.none()

        return apply_query_params(
            qs, self.request,
            search_fields=['source', 'destination'],
            filter_fields=['status', 'vehicle_id', 'driver_id']
        )

    @action(detail=True, methods=['post'])
    def dispatch(self, request, pk=None):
        trip = self.get_object()
        
        with transaction.atomic():
            vehicle = Vehicle.objects.select_for_update().get(id=trip.vehicle_id)
            driver = Driver.objects.select_for_update().get(id=trip.driver_id)
            
            if trip.status != Trip.Status.DRAFT:
                return Response({'status': [f'Trip must be in Draft status to dispatch. Current: {trip.status}']}, status=422)
            if vehicle.status != Vehicle.Status.AVAILABLE:
                return Response({'vehicle_id': [f'Vehicle "{vehicle.name}" is not available. Status: {vehicle.status}']}, status=422)
            if driver.status != Driver.Status.AVAILABLE:
                return Response({'driver_id': [f'Driver "{driver.name}" is not available. Status: {driver.status}']}, status=422)
            if driver.is_license_expired:
                return Response({'driver_id': [f'Driver "{driver.name}" has an expired license.']}, status=422)
            if driver.status == Driver.Status.SUSPENDED:
                return Response({'driver_id': [f'Driver "{driver.name}" is suspended.']}, status=422)
            if trip.cargo_weight_kg > vehicle.max_load_capacity_kg and vehicle.max_load_capacity_kg > 0:
                return Response({'cargo_weight_kg': [f'Cargo weight exceeds vehicle capacity ({vehicle.max_load_capacity_kg} kg).']}, status=422)

            trip.status = Trip.Status.DISPATCHED
            trip.dispatched_at = timezone.now()
            trip.save()

            vehicle.status = Vehicle.Status.ON_TRIP
            vehicle.save()

            driver.status = Driver.Status.ON_TRIP
            driver.save()

        ReportAggregationService().clear_report_caches()
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        trip = self.get_object()
        
        actual_distance_km = request.data.get('actual_distance_km')
        fuel_consumed_liters = request.data.get('fuel_consumed_liters')
        revenue = request.data.get('revenue')
        
        if not actual_distance_km:
            return Response({'actual_distance_km': ['Actual distance is required for trip completion.']}, status=422)

        with transaction.atomic():
            vehicle = Vehicle.objects.select_for_update().get(id=trip.vehicle_id)
            driver = Driver.objects.select_for_update().get(id=trip.driver_id)
            
            if trip.status != Trip.Status.DISPATCHED:
                return Response({'status': [f'Trip must be Dispatched to complete. Current: {trip.status}']}, status=422)

            trip.status = Trip.Status.COMPLETED
            trip.actual_distance_km = actual_distance_km
            if fuel_consumed_liters:
                trip.fuel_consumed_liters = fuel_consumed_liters
            if revenue:
                trip.revenue = revenue
            trip.completed_at = timezone.now()
            trip.save()

            # Update vehicle odometer and status
            vehicle.status = Vehicle.Status.AVAILABLE
            vehicle.odometer_km += Decimal(str(actual_distance_km))
            vehicle.save()

            driver.status = Driver.Status.AVAILABLE
            driver.save()

        ReportAggregationService().clear_report_caches()
        return Response(TripSerializer(trip).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        trip = self.get_object()
        
        with transaction.atomic():
            vehicle = Vehicle.objects.select_for_update().get(id=trip.vehicle_id)
            driver = Driver.objects.select_for_update().get(id=trip.driver_id)

            if trip.status not in [Trip.Status.DRAFT, Trip.Status.DISPATCHED]:
                return Response({'status': [f'Trip cannot be cancelled. Current: {trip.status}']}, status=422)

            if trip.status == Trip.Status.DISPATCHED:
                vehicle.status = Vehicle.Status.AVAILABLE
                vehicle.save()
                driver.status = Driver.Status.AVAILABLE
                driver.save()

            trip.status = Trip.Status.CANCELLED
            trip.cancelled_at = timezone.now()
            trip.save()

        ReportAggregationService().clear_report_caches()
        return Response(TripSerializer(trip).data)

class MaintenanceLogViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceLog.objects.all().select_related('vehicle')
    serializer_class = MaintenanceLogSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(
            qs, self.request, 
            search_fields=['description', 'notes'],
            filter_fields=['status', 'vehicle_id'],
            date_field='start_date'
        )

    def perform_create(self, serializer):
        vehicle_id = self.request.data.get('vehicle_id')
        with transaction.atomic():
            vehicle = Vehicle.objects.select_for_update().get(id=vehicle_id)
            if vehicle.status == Vehicle.Status.ON_TRIP:
                raise serializers.ValidationError({'vehicle_id': [f'Vehicle "{vehicle.name}" is on a trip.']})
            if vehicle.status == Vehicle.Status.RETIRED:
                raise serializers.ValidationError({'vehicle_id': [f'Vehicle "{vehicle.name}" is retired.']})
                
            log = serializer.save(status=MaintenanceLog.Status.OPEN)
            vehicle.status = Vehicle.Status.IN_SHOP
            vehicle.save()

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        log = self.get_object()
        
        if log.status != MaintenanceLog.Status.OPEN:
            return Response({'status': ['Maintenance log is already closed.']}, status=422)
            
        with transaction.atomic():
            log.status = MaintenanceLog.Status.CLOSED
            log.end_date = timezone.now().date()
            log.save()

            vehicle = Vehicle.objects.select_for_update().get(id=log.vehicle_id)
            if vehicle.status != Vehicle.Status.RETIRED:
                # Check for other open maintenance logs
                other_open = MaintenanceLog.objects.filter(
                    vehicle_id=vehicle.id,
                    status=MaintenanceLog.Status.OPEN
                ).exclude(id=log.id).exists()
                
                if not other_open:
                    vehicle.status = Vehicle.Status.AVAILABLE
                    vehicle.save()

        return Response(MaintenanceLogSerializer(log).data)

class FuelLogViewSet(viewsets.ModelViewSet):
    queryset = FuelLog.objects.all().select_related('vehicle', 'trip')
    serializer_class = FuelLogSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(qs, self.request, filter_fields=['vehicle_id', 'trip_id'], date_field='date')

class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.all().select_related('vehicle', 'trip')
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        return apply_query_params(qs, self.request, search_fields=['description'], filter_fields=['vehicle_id', 'trip_id', 'type'], date_field='date')

class VehicleDocumentViewSet(viewsets.ModelViewSet):
    queryset = VehicleDocument.objects.all().select_related('vehicle')
    serializer_class = VehicleDocumentSerializer
    permission_classes = [IsAuthenticated, HasRolePermission]
    pagination_class = LaravelPagination

    def get_queryset(self):
        qs = super().get_queryset()
        
        expired_only = self.request.query_params.get('expired_only')
        if expired_only and expired_only.lower() == 'true':
            qs = qs.filter(expiry_date__lt=timezone.now().date())
            
        expiring_within_days = self.request.query_params.get('expiring_within_days')
        if expiring_within_days:
            days = int(expiring_within_days)
            qs = qs.filter(
                expiry_date__gte=timezone.now().date(),
                expiry_date__lte=timezone.now().date() + timezone.timedelta(days=days)
            )

        return apply_query_params(qs, self.request, filter_fields=['vehicle_id', 'document_type'], date_field='expiry_date')

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        doc = self.get_object()
        if not doc.file_path or not doc.file_path.storage.exists(doc.file_path.name):
            return Response({'message': 'File not found.'}, status=404)
        return FileResponse(doc.file_path.open('rb'), as_attachment=True)

# ── Reports API View ──
class ReportViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, HasRolePermission]
    permission_module = 'reports'

    @action(detail=False, methods=['get'])
    def fuel_efficiency(self, request):
        service = ReportAggregationService()
        data = service.get_fuel_efficiency(
            vehicle_id=request.query_params.get('vehicle_id'),
            start_date=request.query_params.get('start_date'),
            end_date=request.query_params.get('end_date')
        )
        return Response({'message': 'Fuel efficiency report generated.', 'data': data})

    @action(detail=False, methods=['get'])
    def fleet_utilization(self, request):
        service = ReportAggregationService()
        data = service.get_fleet_utilization(
            start_date=request.query_params.get('start_date'),
            end_date=request.query_params.get('end_date')
        )
        return Response({'message': 'Fleet utilization report generated.', 'data': data})

    @action(detail=False, methods=['get'])
    def operational_cost(self, request):
        service = ReportAggregationService()
        data = service.get_operational_cost(
            vehicle_id=request.query_params.get('vehicle_id')
        )
        return Response({'message': 'Operational cost report generated.', 'data': data})

    @action(detail=False, methods=['get'])
    def vehicle_roi(self, request):
        service = ReportAggregationService()
        data = service.get_vehicle_roi(
            vehicle_id=request.query_params.get('vehicle_id')
        )
        return Response({'message': 'Vehicle ROI report generated.', 'data': data})

    @action(detail=False, methods=['get'])
    def export_csv(self, request):
        csv_type = request.query_params.get('type')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if csv_type not in ['trips', 'fuel-logs', 'expenses', 'vehicles']:
            return Response({'error': 'Invalid CSV type.'}, status=400)

        # Helper class for streaming response
        class Echo:
            def write(self, value):
                return value

        def stream_csv(writer, header, rows_query, row_mapper):
            yield writer.writerow(header)
            for row in rows_query:
                yield writer.writerow(row_mapper(row))

        pseudo_buffer = Echo()
        writer = csv.writer(pseudo_buffer)

        response_headers = {
            'Content-Type': 'text/csv',
            'Content-Disposition': f'attachment; filename="{csv_type}_report.csv"',
        }

        if csv_type == 'trips':
            header = ['ID', 'Source', 'Destination', 'Vehicle', 'Driver', 'Status', 'Distance (km)', 'Fuel (L)', 'Revenue', 'Dispatched', 'Completed']
            qs = Trip.objects.all().select_related('vehicle', 'driver')
            if start_date: qs = qs.filter(created_at__gte=start_date)
            if end_date: qs = qs.filter(created_at__lte=end_date)
            
            def mapper(t):
                return [
                    t.id, t.source, t.destination, 
                    t.vehicle.name if t.vehicle else '', 
                    t.driver.name if t.driver else '', 
                    t.status, t.actual_distance_km, t.fuel_consumed_liters, 
                    t.revenue, t.dispatched_at, t.completed_at
                ]
            
            return StreamingHttpResponse(stream_csv(writer, header, qs, mapper), headers=response_headers)

        elif csv_type == 'fuel-logs':
            header = ['ID', 'Vehicle', 'Liters', 'Cost/Liter', 'Total Cost', 'Date', 'Odometer (km)']
            qs = FuelLog.objects.all().select_related('vehicle')
            if start_date: qs = qs.filter(date__gte=start_date)
            if end_date: qs = qs.filter(date__lte=end_date)
            
            def mapper(log):
                return [
                    log.id, log.vehicle.name if log.vehicle else '',
                    log.liters, log.cost_per_liter, log.total_cost,
                    log.date.strftime('%Y-%m-%d') if log.date else '',
                    log.odometer_km
                ]
                
            return StreamingHttpResponse(stream_csv(writer, header, qs, mapper), headers=response_headers)

        elif csv_type == 'expenses':
            header = ['ID', 'Vehicle', 'Type', 'Amount', 'Date', 'Description']
            qs = Expense.objects.all().select_related('vehicle')
            if start_date: qs = qs.filter(date__gte=start_date)
            if end_date: qs = qs.filter(date__lte=end_date)
            
            def mapper(exp):
                return [
                    exp.id, exp.vehicle.name if exp.vehicle else '',
                    exp.type, exp.amount, 
                    exp.date.strftime('%Y-%m-%d') if exp.date else '',
                    exp.description
                ]
                
            return StreamingHttpResponse(stream_csv(writer, header, qs, mapper), headers=response_headers)

        elif csv_type == 'vehicles':
            header = ['ID', 'Registration', 'Name', 'Model', 'Type', 'Status', 'Region', 'Odometer (km)', 'Acquisition Cost']
            qs = Vehicle.objects.all()
            
            def mapper(v):
                return [
                    v.id, v.registration_number, v.name, v.model, v.type,
                    v.status, v.region, v.odometer_km, v.acquisition_cost
                ]
                
            return StreamingHttpResponse(stream_csv(writer, header, qs, mapper), headers=response_headers)


# ── AI Route, Cost & Profit Estimator Endpoints ──
class AICitiesView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'cities': AITripEstimatorService.get_supported_cities(),
        })


class AIEstimateTripView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data
        vehicle_id = data.get('vehicle_id')
        source = data.get('source', '').strip()
        destination = data.get('destination', '').strip()
        driver_id = data.get('driver_id')

        if not vehicle_id or not source or not destination:
            return Response(
                {'error': 'vehicle_id, source, and destination are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        vehicle = get_object_or_404(Vehicle, id=vehicle_id)
        driver = None
        if driver_id:
            driver = get_object_or_404(Driver, id=driver_id)

        def to_float_or_none(val):
            if val is None or val == '':
                return None
            try:
                return float(val)
            except (TypeError, ValueError):
                return None

        estimate = AITripEstimatorService().estimate_trip(
            vehicle=vehicle,
            source=source,
            destination=destination,
            driver=driver,
            cargo_weight_kg=to_float_or_none(data.get('cargo_weight_kg')),
            fuel_price_per_liter=to_float_or_none(data.get('fuel_price_per_liter')),
            custom_distance_km=to_float_or_none(data.get('custom_distance_km')),
            custom_revenue=to_float_or_none(data.get('custom_revenue')),
        )
        return Response({
            'message': 'AI trip estimate calculated successfully.',
            'data': estimate,
        })
