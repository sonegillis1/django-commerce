from common.errors.auth import AuthErrors
from drf_spectacular.utils import OpenApiResponse, extend_schema_serializer
from rest_framework import serializers

class LoginErrorSerializer(serializers.Serializer):
    non_field_errors = serializers.ListField(
        child=serializers.CharField(required=False)
    )
    email = serializers.CharField(required=False)
    username = serializers.CharField(required=False)
    
login_error_response = OpenApiResponse(
    response=LoginErrorSerializer,
    description=AuthErrors.invalid_credentials.message
)
