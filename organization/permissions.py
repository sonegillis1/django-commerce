# organization/permissions.py
from rest_framework.permissions import BasePermission
from .models import BusinessMembership

class IsBusinessOwnerOrManager(BasePermission):
    def has_object_permission(self, request, view, obj):
        membership = BusinessMembership.objects.filter(user=request.user, business=obj).first()
        return membership and membership.role in ['owner', 'manager']
