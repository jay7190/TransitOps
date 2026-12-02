from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# DefaultRouter with trailing_slash=False to match Vue front-end URLs
router = DefaultRouter(trailing_slash=False)
router.register('roles', views.RoleViewSet, basename='roles')
router.register('users', views.UserViewSet, basename='users')
router.register('vehicles', views.VehicleViewSet, basename='vehicles')
router.register('drivers', views.DriverViewSet, basename='drivers')
router.register('trips', views.TripViewSet, basename='trips')
router.register('maintenance-logs', views.MaintenanceLogViewSet, basename='maintenance-logs')
router.register('fuel-logs', views.FuelLogViewSet, basename='fuel-logs')
router.register('expenses', views.ExpenseViewSet, basename='expenses')
router.register('vehicle-documents', views.VehicleDocumentViewSet, basename='vehicle-documents')

urlpatterns = [
    # Authentication Endpoints
    path('register', views.RegisterView.as_view(), name='register'),
    path('login', views.LoginView.as_view(), name='login'),
    path('logout', views.LogoutView.as_view(), name='logout'),
    path('me', views.MeView.as_view(), name='me'),

    # Dashboard Stats
    path('dashboard', views.DashboardView.as_view(), name='dashboard'),

    # AI Trip & Profit Estimator
    path('ai/cities', views.AICitiesView.as_view(), name='ai-cities'),
    path('ai/estimate-trip', views.AIEstimateTripView.as_view(), name='ai-estimate-trip'),

    # Report Endpoints
    path('reports/fuel-efficiency', views.ReportViewSet.as_view({'get': 'fuel_efficiency'}), name='report-fuel-efficiency'),
    path('reports/fleet-utilization', views.ReportViewSet.as_view({'get': 'fleet_utilization'}), name='report-fleet-utilization'),
    path('reports/operational-cost', views.ReportViewSet.as_view({'get': 'operational_cost'}), name='report-operational-cost'),
    path('reports/vehicle-roi', views.ReportViewSet.as_view({'get': 'vehicle_roi'}), name='report-vehicle-roi'),
    path('reports/export/csv', views.ReportViewSet.as_view({'get': 'export_csv'}), name='report-export-csv'),

    # Router Endpoints
    path('', include(router.urls)),
]
