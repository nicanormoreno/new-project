"""
Booking controller (DRF Views).
Handles booking creation, updates, cancellation, and status management.
"""
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from pydantic import ValidationError as PydanticValidationError
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.core.services.booking_service import BookingService
from apps.core.validators.property_validator import (
    BookingCreateSchema,
    BookingUpdateSchema,
    BookingResponseSchema
)
from apps.core.utils.response import APIResponse
from apps.core.utils.exceptions import ValidationError


class BookingController(APIView):
    """RESTful API endpoints for Booking resource."""
    
    permission_classes = [AllowAny]  # In production, require authentication
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = BookingService()
    
    @extend_schema(
        summary="List all bookings",
        description="Get paginated list of bookings with optional filters",
        parameters=[
            OpenApiParameter(name='property_id', type=int),
            OpenApiParameter(name='status', type=str, description='pending, confirmed, cancelled, completed'),
            OpenApiParameter(name='guest_email', type=str),
            OpenApiParameter(name='page', type=int),
            OpenApiParameter(name='page_size', type=int),
        ],
        responses={200: BookingResponseSchema}
    )
    def get(self, request):
        """
        GET /api/v1/bookings/
        List all bookings with filters.
        """
        filters = {}
        
        if 'property_id' in request.query_params:
            filters['property_id'] = int(request.query_params['property_id'])
        
        if 'status' in request.query_params:
            filters['status'] = request.query_params['status']
        
        if 'guest_email' in request.query_params:
            filters['guest_email'] = request.query_params['guest_email']
        
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        
        # Get bookings from service
        result = self.service.get_all_bookings(filters, page, page_size)
        
        return APIResponse.success(result)
    
    @extend_schema(
        summary="Create a new booking",
        description="""
        Create a new booking for a property:
        - Validates property availability
        - Calculates total price with dynamic pricing
        - Creates booking with pending status
        """,
        request=BookingCreateSchema,
        responses={201: BookingResponseSchema}
    )
    def post(self, request):
        """
        POST /api/v1/bookings/
        Create a new booking.
        """
        # Validate request body
        try:
            validated_data = BookingCreateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Create booking through service
        result = self.service.create_booking(validated_data.model_dump())
        
        return APIResponse.created(result, "Booking created successfully")


class BookingDetailController(APIView):
    """RESTful API endpoints for individual Booking resource."""
    
    permission_classes = [AllowAny]  # In production, require authentication
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = BookingService()
    
    @extend_schema(
        summary="Get booking details",
        description="Retrieve detailed information about a specific booking",
        responses={200: BookingResponseSchema}
    )
    def get(self, request, booking_id):
        """
        GET /api/v1/bookings/{id}/
        Get booking details.
        """
        booking_data = self.service.get_booking_by_id(booking_id)
        return APIResponse.success(booking_data)
    
    @extend_schema(
        summary="Update booking",
        description="""
        Update an existing booking:
        - Can modify dates (validates availability)
        - Can update guest information
        - Recalculates price if dates change
        - Cannot modify cancelled/completed bookings
        """,
        request=BookingUpdateSchema,
        responses={200: BookingResponseSchema}
    )
    def put(self, request, booking_id):
        """
        PUT /api/v1/bookings/{id}/
        Update a booking.
        """
        # Validate request body
        try:
            validated_data = BookingUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update booking
        update_dict = validated_data.model_dump(exclude_none=True)
        booking = self.service.update_booking(booking_id, update_dict)
        
        # Serialize response
        booking_data = BookingResponseSchema.model_validate(booking).model_dump()
        
        return APIResponse.success(booking_data, "Booking updated successfully")
    
    @extend_schema(
        summary="Partially update booking",
        description="Partially update an existing booking",
        request=BookingUpdateSchema,
        responses={200: BookingResponseSchema}
    )
    def patch(self, request, booking_id):
        """
        PATCH /api/v1/bookings/{id}/
        Partially update a booking.
        """
        # Validate request body
        try:
            validated_data = BookingUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update booking
        update_dict = validated_data.model_dump(exclude_none=True)
        booking = self.service.update_booking(booking_id, update_dict)
        
        # Serialize response
        booking_data = BookingResponseSchema.model_validate(booking).model_dump()
        
        return APIResponse.success(booking_data, "Booking updated successfully")
    
    @extend_schema(
        summary="Delete booking",
        description="Delete a booking",
        responses={204: None}
    )
    def delete(self, request, booking_id):
        """
        DELETE /api/v1/bookings/{id}/
        Delete a booking.
        """
        self.service.delete_booking(booking_id)
        return APIResponse.no_content("Booking deleted successfully")


class BookingCancelController(APIView):
    """Booking cancellation endpoint."""
    
    permission_classes = [AllowAny]  # In production, require authentication
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = BookingService()
    
    @extend_schema(
        summary="Cancel a booking",
        description="Cancel a pending or confirmed booking",
        responses={200: BookingResponseSchema}
    )
    def post(self, request, booking_id):
        """
        POST /api/v1/bookings/{id}/cancel/
        Cancel a booking.
        """
        booking = self.service.cancel_booking(booking_id)
        booking_data = BookingResponseSchema.model_validate(booking).model_dump()
        
        return APIResponse.success(booking_data, "Booking cancelled successfully")


class BookingConfirmController(APIView):
    """Booking confirmation endpoint."""
    
    permission_classes = [AllowAny]  # In production, require admin/manager authentication
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = BookingService()
    
    @extend_schema(
        summary="Confirm a booking",
        description="Confirm a pending booking (admin/manager only)",
        responses={200: BookingResponseSchema}
    )
    def post(self, request, booking_id):
        """
        POST /api/v1/bookings/{id}/confirm/
        Confirm a pending booking.
        """
        booking = self.service.confirm_booking(booking_id)
        booking_data = BookingResponseSchema.model_validate(booking).model_dump()
        
        return APIResponse.success(booking_data, "Booking confirmed successfully")


class BookingCompleteController(APIView):
    """Booking completion endpoint."""
    
    permission_classes = [AllowAny]  # In production, require admin/manager authentication
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = BookingService()
    
    @extend_schema(
        summary="Complete a booking",
        description="Mark a confirmed booking as completed after check-out (admin/manager only)",
        responses={200: BookingResponseSchema}
    )
    def post(self, request, booking_id):
        """
        POST /api/v1/bookings/{id}/complete/
        Mark booking as completed.
        """
        booking = self.service.complete_booking(booking_id)
        booking_data = BookingResponseSchema.model_validate(booking).model_dump()
        
        return APIResponse.success(booking_data, "Booking completed successfully")

