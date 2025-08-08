# organization/serializers.py
from rest_framework import serializers
from .models import Business, BusinessMembership, BusinessSettings, BusinessInvitation, BusinessAuditLog

class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = '__all__'
        read_only_fields = ['business']

class BusinessSerializer(serializers.ModelSerializer):
    settings = BusinessSettingsSerializer(read_only=True)

    class Meta:
        model = Business
        fields = ['id', 'name', 'description', 'created_by', 'created_at', 'settings']
        read_only_fields = ['created_by', 'created_at']

class BusinessMembershipSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    business_name = serializers.CharField(source="business.name", read_only=True)

    class Meta:
        model = BusinessMembership
        fields = ['id', 'user', 'user_email', 'business', 'business_name', 'role', 'joined_at']
        read_only_fields = ['joined_at']

class BusinessInvitationSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessInvitation
        fields = ['id', 'business', 'email', 'role', 'token', 'invited_by', 'created_at', 'accepted']
        read_only_fields = ['token', 'invited_by', 'created_at', 'accepted']

class BusinessAuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = BusinessAuditLog
        fields = ['id', 'business', 'user_email', 'action', 'extra_data', 'created_at']
