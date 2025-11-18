"""
Centralized exception handler for Django REST Framework.
Returns consistent JSON error structures.
"""
import logging
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from pydantic import ValidationError as PydanticValidationError
from apps.core.utils.exceptions import APIException

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error responses.
    
    Args:
        exc: The exception instance
        context: The context of the request
        
    Returns:
        Response object with error details
    """
    # Call DRF's default exception handler first
    response = drf_exception_handler(exc, context)
    
    # Handle custom API exceptions
    if isinstance(exc, APIException):
        return Response(
            exc.to_dict(),
            status=exc.status_code
        )
    
    # Handle Pydantic validation errors
    if isinstance(exc, PydanticValidationError):
        errors = {}
        for error in exc.errors():
            field = '.'.join(str(loc) for loc in error['loc'])
            errors[field] = error['msg']
        
        return Response(
            {
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Validation failed',
                    'details': errors
                }
            },
            status=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
    
    # Handle Django validation errors
    if isinstance(exc, DjangoValidationError):
        return Response(
            {
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Validation failed',
                    'details': exc.message_dict if hasattr(exc, 'message_dict') else {'non_field_errors': exc.messages}
                }
            },
            status=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
    
    # Handle DRF exceptions
    if response is not None:
        error_data = {
            'success': False,
            'error': {
                'code': response.status_text.upper().replace(' ', '_'),
                'message': response.status_text,
                'details': response.data
            }
        }
        response.data = error_data
        return response
    
    # Handle unexpected exceptions
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    
    # Don't expose stack traces in production
    error_message = "An unexpected error occurred"
    
    return Response(
        {
            'success': False,
            'error': {
                'code': 'INTERNAL_SERVER_ERROR',
                'message': error_message,
                'details': {}
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

