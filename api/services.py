import hashlib
import json
from decimal import Decimal
from django.core.cache import cache
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Vehicle, Driver, Trip, FuelLog, Expense, MaintenanceLog

class ReportAggregationService:
    def get_dashboard_kpis(self, filters=None):
        filters = filters or {}
        has_filters = bool(filters.get('type') or filters.get('region') or filters.get('status'))
        
        # Build cache key
        filter_str = json.dumps(filters, sort_keys=True)
        cache_key = f"dashboard_kpis_{hashlib.md5(filter_str.encode()).hexdigest()}"
        
        def fetch_data():
            vehicle_query = Vehicle.objects.all()
            
            # Apply vehicle filters
            if filters.get('type'):
                vehicle_query = vehicle_query.filter(type=filters['type'])
            if filters.get('region'):
                vehicle_query = vehicle_query.filter(region=filters['region'])
            if filters.get('status'):
                vehicle_query = vehicle_query.filter(status=filters['status'])
                
            total_vehicles = vehicle_query.count()
            available_vehicles = vehicle_query.filter(status=Vehicle.Status.AVAILABLE).count()
            on_trip_vehicles = vehicle_query.filter(status=Vehicle.Status.ON_TRIP).count()
            in_shop_vehicles = vehicle_query.filter(status=Vehicle.Status.IN_SHOP).count()
            retired_vehicles = vehicle_query.filter(status=Vehicle.Status.RETIRED).count()
            
            matching_vehicle_ids = list(vehicle_query.values_list('id', flat=True)) if has_filters else None
            
            # Trips
            trip_query = Trip.objects.all()
            if matching_vehicle_ids is not None:
                trip_query = trip_query.filter(vehicle_id__in=matching_vehicle_ids)
                
            active_trips = trip_query.filter(status=Trip.Status.DISPATCHED).count()
            pending_trips = trip_query.filter(status=Trip.Status.DRAFT).count()
            completed_trips = trip_query.filter(status=Trip.Status.COMPLETED).count()
            
            # Drivers
            if matching_vehicle_ids is not None:
                active_driver_ids = Trip.objects.filter(
                    vehicle_id__in=matching_vehicle_ids,
                    status=Trip.Status.DISPATCHED
                ).values_list('driver_id', flat=True).distinct()
                drivers_on_duty = len([d for d in active_driver_ids if d is not None])
                
                all_driver_ids = Trip.objects.filter(
                    vehicle_id__in=matching_vehicle_ids
                ).values_list('driver_id', flat=True).distinct()
                all_drivers_count = len([d for d in all_driver_ids if d is not None])
                
                total_drivers = max(all_drivers_count, drivers_on_duty)
                available_drivers = max(0, Driver.objects.filter(status=Driver.Status.AVAILABLE).count())
            else:
                drivers_on_duty = Driver.objects.filter(status=Driver.Status.ON_TRIP).count()
                available_drivers = Driver.objects.filter(status=Driver.Status.AVAILABLE).count()
                total_drivers = Driver.objects.count()
                
            # Fleet utilization %
            active_fleet = total_vehicles - retired_vehicles
            fleet_utilization = round((on_trip_vehicles / active_fleet) * 100, 2) if active_fleet > 0 else 0.0
            
            # Financial KPIs
            completed_trip_query = Trip.objects.filter(status=Trip.Status.COMPLETED)
            fuel_log_query = FuelLog.objects.all()
            expense_query = Expense.objects.all()
            maintenance_log_query = MaintenanceLog.objects.all()
            
            if matching_vehicle_ids is not None:
                completed_trip_query = completed_trip_query.filter(vehicle_id__in=matching_vehicle_ids)
                fuel_log_query = fuel_log_query.filter(vehicle_id__in=matching_vehicle_ids)
                expense_query = expense_query.filter(vehicle_id__in=matching_vehicle_ids)
                maintenance_log_query = maintenance_log_query.filter(vehicle_id__in=matching_vehicle_ids)
                
            total_revenue = completed_trip_query.aggregate(total=Sum('revenue'))['total'] or 0.0
            total_fuel_cost = fuel_log_query.aggregate(total=Sum('total_cost'))['total'] or 0.0
            total_expenses = expense_query.aggregate(total=Sum('amount'))['total'] or 0.0
            total_maintenance_cost = maintenance_log_query.aggregate(total=Sum('cost'))['total'] or 0.0
            
            net_profit = float(total_revenue) - float(total_fuel_cost) - float(total_expenses) - float(total_maintenance_cost)
            
            return {
                'vehicles': {
                    'total': total_vehicles,
                    'available': available_vehicles,
                    'on_trip': on_trip_vehicles,
                    'in_shop': in_shop_vehicles,
                    'retired': retired_vehicles,
                },
                'trips': {
                    'active': active_trips,
                    'pending': pending_trips,
                    'completed': completed_trips,
                },
                'drivers': {
                    'total': total_drivers,
                    'on_duty': drivers_on_duty,
                    'available': available_drivers,
                },
                'fleet_utilization_percent': fleet_utilization,
                'financials': {
                    'total_revenue': float(total_revenue),
                    'total_fuel_cost': float(total_fuel_cost),
                    'total_expenses': float(total_expenses),
                    'total_maintenance_cost': float(total_maintenance_cost),
                    'net_profit': net_profit,
                }
            }
            
        return cache.get_or_set(cache_key, fetch_data, 5)

    def get_fuel_efficiency(self, vehicle_id=None, start_date=None, end_date=None):
        params = [vehicle_id, start_date, end_date]
        param_str = json.dumps(params)
        cache_key = f"report_fuel_efficiency_{hashlib.md5(param_str.encode()).hexdigest()}"
        
        def fetch_data():
            query = Trip.objects.filter(
                status=Trip.Status.COMPLETED,
                actual_distance_km__isnull=False,
                fuel_consumed_liters__isnull=False,
                fuel_consumed_liters__gt=0
            )
            
            if vehicle_id:
                query = query.filter(vehicle_id=vehicle_id)
            if start_date:
                query = query.filter(completed_at__gte=start_date)
            if end_date:
                query = query.filter(completed_at__lte=end_date)
                
            # Perform aggregation group by vehicle_id
            results = query.values('vehicle_id', 'vehicle__name', 'vehicle__registration_number').annotate(
                total_distance=Sum('actual_distance_km'),
                total_fuel=Sum('fuel_consumed_liters'),
                trip_count=Count('id')
            )
            
            data = []
            for row in results:
                total_dist = float(row['total_distance'] or 0.0)
                total_fuel = float(row['total_fuel'] or 0.0)
                km_per_liter = round(total_dist / total_fuel, 2) if total_fuel > 0 else 0.0
                
                data.append({
                    'vehicle_id': row['vehicle_id'],
                    'vehicle_name': row['vehicle__name'],
                    'registration_number': row['vehicle__registration_number'],
                    'total_distance_km': total_dist,
                    'total_fuel_liters': total_fuel,
                    'km_per_liter': km_per_liter,
                    'trip_count': row['trip_count'],
                })
            return data
            
        return cache.get_or_set(cache_key, fetch_data, 120)

    def get_fleet_utilization(self, start_date=None, end_date=None):
        params = [start_date, end_date]
        param_str = json.dumps(params)
        cache_key = f"report_fleet_utilization_{hashlib.md5(param_str.encode()).hexdigest()}"
        
        def fetch_data():
            vehicles = Vehicle.objects.exclude(status=Vehicle.Status.RETIRED)
            
            data = []
            for vehicle in vehicles:
                trip_filter_completed = Q(status=Trip.Status.COMPLETED)
                if start_date:
                    trip_filter_completed &= Q(completed_at__gte=start_date)
                if end_date:
                    trip_filter_completed &= Q(completed_at__lte=end_date)
                    
                completed_trips_count = vehicle.trips.filter(trip_filter_completed).count()
                
                trip_filter_days = Q(status=Trip.Status.COMPLETED)
                if start_date:
                    trip_filter_days &= Q(dispatched_at__gte=start_date)
                if end_date:
                    trip_filter_days &= Q(completed_at__lte=end_date)
                    
                days_on_trip_count = vehicle.trips.filter(trip_filter_days).count()
                
                if start_date and end_date:
                    from datetime import datetime
                    try:
                        parsed_start = datetime.strptime(start_date, '%Y-%m-%d')
                        parsed_end = datetime.strptime(end_date, '%Y-%m-%d')
                        total_days = max(1, (parsed_end - parsed_start).days)
                    except ValueError:
                        total_days = max(1, (timezone.now() - vehicle.created_at).days)
                else:
                    total_days = max(1, (timezone.now() - vehicle.created_at).days)
                    
                utilization = round((days_on_trip_count / total_days) * 100, 2) if total_days > 0 else 0.0
                
                data.append({
                    'vehicle_id': vehicle.id,
                    'vehicle_name': vehicle.name,
                    'registration_number': vehicle.registration_number,
                    'status': vehicle.status,
                    'completed_trips': completed_trips_count,
                    'utilization_percent': min(100.0, float(utilization)),
                })
            return data
            
        return cache.get_or_set(cache_key, fetch_data, 120)

    def get_operational_cost(self, vehicle_id=None):
        cache_key = f"report_operational_cost_{vehicle_id or 'all'}"
        
        def fetch_data():
            query = Vehicle.objects.all()
            if vehicle_id:
                query = query.filter(id=vehicle_id)
                
            data = []
            for vehicle in query:
                fuel_cost = float(vehicle.fuel_logs.aggregate(total=Sum('total_cost'))['total'] or 0.0)
                expense_cost = float(vehicle.expenses.aggregate(total=Sum('amount'))['total'] or 0.0)
                maintenance_cost = float(vehicle.maintenance_logs.aggregate(total=Sum('cost'))['total'] or 0.0)
                total_cost = fuel_cost + expense_cost + maintenance_cost
                
                total_distance = float(vehicle.trips.filter(status=Trip.Status.COMPLETED).aggregate(total=Sum('actual_distance_km'))['total'] or 0.0)
                cost_per_km = round(total_cost / total_distance, 2) if total_distance > 0 else 0.0
                
                data.append({
                    'vehicle_id': vehicle.id,
                    'vehicle_name': vehicle.name,
                    'registration_number': vehicle.registration_number,
                    'fuel_cost': fuel_cost,
                    'expense_cost': expense_cost,
                    'maintenance_cost': maintenance_cost,
                    'total_cost': total_cost,
                    'total_distance_km': total_distance,
                    'cost_per_km': cost_per_km,
                })
            return data
            
        return cache.get_or_set(cache_key, fetch_data, 120)

    def get_vehicle_roi(self, vehicle_id=None):
        cache_key = f"report_vehicle_roi_{vehicle_id or 'all'}"
        
        def fetch_data():
            query = Vehicle.objects.all()
            if vehicle_id:
                query = query.filter(id=vehicle_id)
                
            data = []
            for vehicle in query:
                revenue = float(vehicle.trips.filter(status=Trip.Status.COMPLETED).aggregate(total=Sum('revenue'))['total'] or 0.0)
                fuel_cost = float(vehicle.fuel_logs.aggregate(total=Sum('total_cost'))['total'] or 0.0)
                expense_cost = float(vehicle.expenses.aggregate(total=Sum('amount'))['total'] or 0.0)
                maintenance_cost = float(vehicle.maintenance_logs.aggregate(total=Sum('cost'))['total'] or 0.0)
                total_cost = fuel_cost + expense_cost + maintenance_cost
                
                acquisition_cost = float(vehicle.acquisition_cost)
                roi = round(((revenue - total_cost) / acquisition_cost) * 100, 2) if acquisition_cost > 0 else 0.0
                
                data.append({
                    'vehicle_id': vehicle.id,
                    'vehicle_name': vehicle.name,
                    'registration_number': vehicle.registration_number,
                    'total_revenue': revenue,
                    'total_cost': total_cost,
                    'acquisition_cost': acquisition_cost,
                    'net_profit': revenue - total_cost,
                    'roi_percent': roi,
                })
            return data
            
        return cache.get_or_set(cache_key, fetch_data, 120)

    def clear_report_caches(self):
        # Clear main KPI defaults and summary views
        cache.delete(f"dashboard_kpis_{hashlib.md5(json.dumps({}, sort_keys=True).encode()).hexdigest()}")
        cache.delete('report_operational_cost_all')
        cache.delete('report_vehicle_roi_all')
