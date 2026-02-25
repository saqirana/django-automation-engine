"""
Permission classes for authentication and authorization.
"""

from rest_framework.permissions import BasePermission
from core import UserRole


class IsAdmin(BasePermission):
    """
    Permission check for admin users only.
    """
    message = 'You do not have permission to perform this action. Admin access required.'

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == UserRole.ADMIN
        )


class IsWorkflowManager(BasePermission):
    """
    Permission check for workflow managers and admins.
    """
    message = 'You do not have permission to manage workflows.'

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role in [UserRole.WORKFLOW_MANAGER, UserRole.ADMIN]
        )


class IsOperator(BasePermission):
    """
    Permission check for operators and higher roles.
    """
    message = 'You do not have permission to perform this action.'

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated
        )


class IsOwner(BasePermission):
    """
    Permission check to ensure user can only access their own data.
    """
    message = 'You do not have permission to access this resource.'

    def has_object_permission(self, request, view, obj):
        # Allow access if user is the owner or is admin
        return obj.user == request.user or request.user.role == UserRole.ADMIN


class IsOwnerOrganization(BasePermission):
    """
    Permission check for organization-level access.
    Users can only access data from their organization.
    """
    message = 'You do not have permission to access this resource.'

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        # Allow access if user belongs to the same organization or is admin
        user_org_id = request.user.organization_id
        obj_org_id = getattr(obj, 'organization_id', None)

        return (
            obj_org_id == user_org_id or
            request.user.role == UserRole.ADMIN
        )

