"""
User controller (DRF Views).
Controllers are kept thin - they only handle HTTP requests/responses.
All business logic is delegated to services.
"""
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from pydantic import ValidationError as PydanticValidationError
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.core.services.user_service import UserService
from apps.core.validators.user_validator import (
    UserCreateSchema,
    UserUpdateSchema,
    UserResponseSchema,
    PaginationQuerySchema
)
from apps.core.utils.response import APIResponse
from apps.core.utils.exceptions import ValidationError


class UserController(APIView):
    """RESTful API endpoints for User resource."""
    
    permission_classes = [IsAuthenticated]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = UserService()
    
    @extend_schema(
        summary="List all users",
        description="Get a paginated list of all users",
        parameters=[
            OpenApiParameter(name='page', type=int, description='Page number'),
            OpenApiParameter(name='page_size', type=int, description='Items per page'),
        ],
        responses={200: UserResponseSchema}
    )
    def get(self, request):
        """
        GET /api/v1/users/
        List all users with pagination.
        """
        # Validate query parameters with Pydantic
        try:
            pagination = PaginationQuerySchema(
                page=int(request.query_params.get('page', 1)),
                page_size=int(request.query_params.get('page_size', 20))
            )
        except PydanticValidationError as e:
            raise ValidationError(message="Invalid pagination parameters", details=e.errors())
        
        # Get users from service
        result = self.service.get_all_users(
            page=pagination.page,
            page_size=pagination.page_size
        )
        
        # Serialize users with Pydantic
        users_data = [
            UserResponseSchema.model_validate(user).model_dump()
            for user in result['users']
        ]
        
        return APIResponse.success({
            'users': users_data,
            'pagination': result['pagination']
        })
    
    @extend_schema(
        summary="Create a new user",
        description="Register a new user",
        request=UserCreateSchema,
        responses={201: UserResponseSchema}
    )
    def post(self, request):
        """
        POST /api/v1/users/
        Create a new user.
        """
        # Validate request body with Pydantic
        try:
            validated_data = UserCreateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Create user through service
        user = self.service.create_user(validated_data.model_dump())
        
        # Serialize response
        user_data = UserResponseSchema.model_validate(user).model_dump()
        
        return APIResponse.created(user_data, "User created successfully")


class UserDetailController(APIView):
    """RESTful API endpoints for individual User resource."""
    
    permission_classes = [IsAuthenticated]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = UserService()
    
    @extend_schema(
        summary="Get user by ID",
        description="Retrieve a specific user by ID",
        responses={200: UserResponseSchema}
    )
    def get(self, request, user_id):
        """
        GET /api/v1/users/{id}/
        Get a single user by ID.
        """
        user = self.service.get_user_by_id(user_id)
        user_data = UserResponseSchema.model_validate(user).model_dump()
        return APIResponse.success(user_data)
    
    @extend_schema(
        summary="Update user",
        description="Update an existing user",
        request=UserUpdateSchema,
        responses={200: UserResponseSchema}
    )
    def put(self, request, user_id):
        """
        PUT /api/v1/users/{id}/
        Update a user (full update).
        """
        # Validate request body with Pydantic
        try:
            validated_data = UserUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update user through service
        update_dict = validated_data.model_dump(exclude_none=True)
        user = self.service.update_user(user_id, update_dict)
        
        # Serialize response
        user_data = UserResponseSchema.model_validate(user).model_dump()
        
        return APIResponse.success(user_data, "User updated successfully")
    
    @extend_schema(
        summary="Partially update user",
        description="Partially update an existing user",
        request=UserUpdateSchema,
        responses={200: UserResponseSchema}
    )
    def patch(self, request, user_id):
        """
        PATCH /api/v1/users/{id}/
        Update a user (partial update).
        """
        # Validate request body with Pydantic
        try:
            validated_data = UserUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update user through service
        update_dict = validated_data.model_dump(exclude_none=True)
        user = self.service.update_user(user_id, update_dict)
        
        # Serialize response
        user_data = UserResponseSchema.model_validate(user).model_dump()
        
        return APIResponse.success(user_data, "User updated successfully")
    
    @extend_schema(
        summary="Delete user",
        description="Delete a user by ID",
        responses={204: None}
    )
    def delete(self, request, user_id):
        """
        DELETE /api/v1/users/{id}/
        Delete a user.
        """
        self.service.delete_user(user_id)
        return APIResponse.no_content("User deleted successfully")

