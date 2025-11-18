"""
Authentication controller.
Handles user login and token refresh.
"""
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from pydantic import ValidationError as PydanticValidationError
from drf_spectacular.utils import extend_schema

from apps.core.services.auth_service import AuthService
from apps.core.validators.user_validator import UserLoginSchema, UserResponseSchema
from apps.core.utils.response import APIResponse
from apps.core.utils.exceptions import ValidationError


class AuthController(APIView):
    """Authentication endpoints."""
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = AuthService()
    
    @extend_schema(
        summary="User login",
        description="Authenticate user and receive JWT tokens",
        request=UserLoginSchema,
        responses={200: {
            'type': 'object',
            'properties': {
                'user': UserResponseSchema,
                'access_token': {'type': 'string'},
                'refresh_token': {'type': 'string'}
            }
        }}
    )
    def post(self, request):
        """
        POST /api/v1/auth/login/
        Login user and return JWT tokens.
        """
        # Validate request body with Pydantic
        try:
            validated_data = UserLoginSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Authenticate user through service
        result = self.service.login(
            email=validated_data.email,
            password=validated_data.password
        )
        
        # Serialize user data
        user_data = UserResponseSchema.model_validate(result['user']).model_dump()
        
        return APIResponse.success({
            'user': user_data,
            'access_token': result['access_token'],
            'refresh_token': result['refresh_token']
        }, "Login successful")


class TokenRefreshController(APIView):
    """Token refresh endpoint."""
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = AuthService()
    
    @extend_schema(
        summary="Refresh access token",
        description="Generate new access token from refresh token",
        request={
            'type': 'object',
            'properties': {
                'refresh_token': {'type': 'string'}
            }
        },
        responses={200: {
            'type': 'object',
            'properties': {
                'access_token': {'type': 'string'}
            }
        }}
    )
    def post(self, request):
        """
        POST /api/v1/auth/refresh/
        Refresh access token.
        """
        refresh_token = request.data.get('refresh_token')
        
        if not refresh_token:
            raise ValidationError(message="Refresh token is required")
        
        result = self.service.refresh_token(refresh_token)
        
        return APIResponse.success(result, "Token refreshed successfully")

