"""
Custom exception classes for standardized error handling.
All exceptions follow OWASP security recommendations.
"""
from rest_framework import status
from typing import Optional, Any, Dict


class APIException(Exception):
    """Base exception class for all API errors."""
    
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "An error occurred"
    error_code = "INTERNAL_SERVER_ERROR"
    
    def __init__(self, message: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for JSON response."""
        return {
            'success': False,
            'error': {
                'code': self.error_code,
                'message': self.message,
                'details': self.details
            }
        }


class BadRequestError(APIException):
    """Exception for 400 Bad Request errors."""
    
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Bad request"
    error_code = "BAD_REQUEST"


class UnauthorizedError(APIException):
    """Exception for 401 Unauthorized errors."""
    
    status_code = status.HTTP_401_UNAUTHORIZED
    default_message = "Unauthorized"
    error_code = "UNAUTHORIZED"


class ForbiddenError(APIException):
    """Exception for 403 Forbidden errors."""
    
    status_code = status.HTTP_403_FORBIDDEN
    default_message = "Forbidden"
    error_code = "FORBIDDEN"


class NotFoundError(APIException):
    """Exception for 404 Not Found errors."""
    
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Resource not found"
    error_code = "NOT_FOUND"


class ConflictError(APIException):
    """Exception for 409 Conflict errors."""
    
    status_code = status.HTTP_409_CONFLICT
    default_message = "Resource conflict"
    error_code = "CONFLICT"


class ValidationError(APIException):
    """Exception for 422 Unprocessable Entity (validation errors)."""
    
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_message = "Validation error"
    error_code = "VALIDATION_ERROR"


class TooManyRequestsError(APIException):
    """Exception for 429 Too Many Requests errors."""
    
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_message = "Too many requests"
    error_code = "TOO_MANY_REQUESTS"


class InternalServerError(APIException):
    """Exception for 500 Internal Server Error."""
    
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Internal server error"
    error_code = "INTERNAL_SERVER_ERROR"

