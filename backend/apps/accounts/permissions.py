from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Allows access strictly to authenticated users with the ADMIN role."""

    message = 'Administrator privileges are required for this action.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'is_admin_role', False))


class IsCustomerRole(BasePermission):
    """Allows access strictly to authenticated users with the CUSTOMER role."""

    message = 'Customer account privileges are required for this action.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, 'role', None) == 'CUSTOMER')


class IsCustomerOwnerOrAdmin(BasePermission):
    """Object-level check allowing the owning customer or an administrator."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, 'is_admin_role', False):
            return True
        if hasattr(obj, 'customer') and getattr(obj.customer, 'user_id', None) == user.id:
            return True
        if hasattr(obj, 'user_id') and obj.user_id == user.id:
            return True
        return False
