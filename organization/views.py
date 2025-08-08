# organization/views.py
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .models import Business, BusinessMembership, BusinessSettings, BusinessInvitation, BusinessAuditLog
from .serializers import (
    BusinessSerializer, BusinessMembershipSerializer,
    BusinessSettingsSerializer, BusinessInvitationSerializer,
    BusinessAuditLogSerializer
)
from .permissions import IsBusinessOwnerOrManager

class BusinessListCreateView(generics.ListCreateAPIView):
    serializer_class = BusinessSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Business.objects.filter(members__user=self.request.user)

    @extend_schema(summary="List or Create Businesses")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary="Create a New Business")
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def perform_create(self, serializer):
        business = serializer.save(created_by=self.request.user)
        BusinessMembership.objects.create(user=self.request.user, business=business, role='owner')
        BusinessSettings.objects.create(business=business)
        BusinessAuditLog.objects.create(business=business, user=self.request.user, action="Created business")


class BusinessDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BusinessSerializer
    permission_classes = [permissions.IsAuthenticated, IsBusinessOwnerOrManager]
    queryset = Business.objects.all()

    @extend_schema(summary="Retrieve, Update, or Delete a Business")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class BusinessMembershipView(generics.ListCreateAPIView):
    serializer_class = BusinessMembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        business_id = self.kwargs.get('business_id')
        return BusinessMembership.objects.filter(business_id=business_id)

    @extend_schema(summary="List or Add Members to a Business")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def perform_create(self, serializer):
        business_id = self.kwargs.get('business_id')
        serializer.save(business_id=business_id)
        BusinessAuditLog.objects.create(business_id=business_id, user=self.request.user, action="Added a member")


class BusinessInvitationView(generics.CreateAPIView):
    serializer_class = BusinessInvitationSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Invite a User to a Business")
    def post(self, request, *args, **kwargs):
        business_id = request.data.get('business')
        business = get_object_or_404(Business, id=business_id)
        # Send email
        token = uuid.uuid4()
        link = f"{request.build_absolute_uri('/accept-invite/')}?token={token}"
        send_mail("Business Invitation", f"Join {business.name}: {link}", "noreply@marketplace.com", [request.data['email']])
        return super().post(request, *args, **kwargs)


class BusinessSettingsView(generics.RetrieveUpdateAPIView):
    serializer_class = BusinessSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = BusinessSettings.objects.all()

    @extend_schema(summary="Retrieve or Update Business Settings")
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)


class BusinessAuditLogView(generics.ListAPIView):
    serializer_class = BusinessAuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        business_id = self.kwargs.get('business_id')
        return BusinessAuditLog.objects.filter(business_id=business_id).order_by('-created_at')

    @extend_schema(summary="View Business Audit Logs")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
