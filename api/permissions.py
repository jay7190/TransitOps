from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import BasePermission
from rest_framework import exceptions

class BearerTokenAuthentication(TokenAuthentication):
    """
    Custom Token authentication class to support Bearer keyword.
    Laravel Sanctum uses "Bearer <token>" instead of DRF's "Token <token>".
    """
    keyword = 'Bearer'

class HasRolePermission(BasePermission):
    """
    Custom DRF permission checking role permissions against request.user.
    Maps CRUD view actions to standard module permission strings.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
            
        # Super Admins always have access
        if request.user.role and '*' in request.user.role.permissions:
            return True

        # Resolve model name / module name from the view's queryset or custom config
        module = getattr(view, 'permission_module', None)
        if not module:
            # Fallback to model name lowercase (e.g. Vehicle -> vehicles)
            model = getattr(view, 'queryset', None) and view.queryset.model
            if model:
                module = model._meta.model_name
                # pluralize for laravel compatibility
                if not module.endswith('s') and module != 'expense' and module != 'maintenance_log' and module != 'vehicle_document':
                    module = f"{module}s"
                elif module == 'maintenance_log':
                    module = 'maintenance'
                elif module == 'vehicle_document':
                    module = 'documents'
                elif module == 'expense':
                    module = 'expenses'
                elif module == 'fuel_log':
                    module = 'fuel-logs'
            else:
                return True # If no model and no explicit module, allow (e.g., custom actions with custom auth)

        # Action mapping
        action = view.action
        
        # Determine permission required
        required_permission = f"{module}.{action}"
        
        # Normalize DRF default actions to Laravel style
        action_map = {
            'list': 'index',
            'retrieve': 'view',
            'create': 'create',
            'update': 'update',
            'partial_update': 'update',
            'destroy': 'delete',
        }
        
        mapped_action = action_map.get(action, action)
        required_permission = f"{module}.{mapped_action}"
        
        # Override special action mappings
        if module == 'trips':
            if action == 'complete':
                required_permission = 'trips.complete'
            elif action == 'dispatch':
                required_permission = 'trips.dispatch'
            elif action == 'cancel':
                required_permission = 'trips.cancel'
                
        elif module == 'maintenance':
            if action == 'close':
                required_permission = 'maintenance.close'
                
        elif module == 'documents':
            if action == 'download':
                required_permission = 'documents.download'

        # Special check for driver self views (drivers can only view their own assigned trips)
        if request.user.role and request.user.role.slug == 'driver':
            # Driver check
            if required_permission in ['trips.index', 'trips.view']:
                required_permission = 'trips.view-own'
            elif required_permission == 'trips.complete':
                required_permission = 'trips.complete'

        return request.user.has_permission(required_permission)
