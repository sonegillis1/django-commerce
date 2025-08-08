# accounts/serializers.py
from common.errors.auth import AuthErrors
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')

class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(required=False)
    username = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data.get('email') is None and data.get('username') is None:
            raise serializers.ValidationError({"non_field_errors": [AuthErrors.username_or_email_required]}, code=AuthErrors.username_or_email_required.code)
        user = None
        if data.get('email'):
            user = authenticate(email=data['email'], password=data['password'])
        else:
            user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError({"non_field_errors": [AuthErrors.invalid_credentials]}, code=AuthErrors.invalid_credentials.code)
        return {'user': user}

class MagicLinkSerializer(serializers.Serializer):
    email = serializers.EmailField()

class MagicLinkVerifySerializer(serializers.Serializer):
    token = serializers.UUIDField()

class VerificationCodeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField()
