"""
Standardized API response utilities.
"""
from rest_framework.response import Response
from rest_framework import status
from typing import Any, Optional, Dict


class APIResponse:
    """Helper class for consistent API responses."""
    
    @staticmethod
    def success(data: Any = None, message: str = "Success", status_code: int = status.HTTP_200_OK) -> Response:
        """
        Return a successful response.
        
        Args:
            data: The response data
            message: Success message
            status_code: HTTP status code
            
        Returns:
            Response object
        """
        response_data = {
            'success': True,
            'message': message,
            'data': data
        }
        return Response(response_data, status=status_code)
    
    @staticmethod
    def created(data: Any = None, message: str = "Resource created successfully") -> Response:
        """
        Return a 201 Created response.
        
        Args:
            data: The created resource data
            message: Success message
            
        Returns:
            Response object
        """
        return APIResponse.success(data, message, status.HTTP_201_CREATED)
    
    @staticmethod
    def no_content(message: str = "Operation completed successfully") -> Response:
        """
        Return a 204 No Content response.
        
        Args:
            message: Success message
            
        Returns:
            Response object
        """
        return Response(
            {
                'success': True,
                'message': message
            },
            status=status.HTTP_204_NO_CONTENT
        )

