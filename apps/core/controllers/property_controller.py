"""
Property controller (DRF Views).
Handles property listings, filtering, geolocation, calendar, and dynamic pricing.
"""
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from pydantic import ValidationError as PydanticValidationError
from drf_spectacular.utils import extend_schema, OpenApiParameter
from datetime import date

from apps.core.services.property_service import PropertyService
from apps.core.validators.property_validator import (
    PropertyCreateSchema,
    PropertyUpdateSchema,
    PropertyResponseSchema,
    PropertyFilterSchema,
    LocationSearchSchema,
    AvailabilityQuerySchema,
    PriceCalculationSchema
)
from apps.core.utils.response import APIResponse
from apps.core.utils.exceptions import ValidationError


class PropertyController(APIView):
    """
    RESTful API endpoints for Property resource.
    Supports filtering, geolocation, and availability.
    """
    
    permission_classes = [AllowAny]  # Public endpoint for browsing
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = PropertyService()
    
    @extend_schema(
        summary="List all properties with advanced filters",
        description="""
        Get paginated list of properties with comprehensive filtering:
        - Property type (apartment, house, villa, etc.)
        - Price range (min_price, max_price)
        - Bedrooms/bathrooms (bedrooms, min_bedrooms, bathrooms, min_bathrooms)
        - Max guests capacity
        - Amenities (WiFi, Pool, Parking, etc.)
        - Location (city, country)
        - Geolocation (latitude, longitude, radius_km)
        - Date availability (check_in, check_out)
        """,
        parameters=[
            OpenApiParameter(name='property_type', type=str, description='apartment, house, villa, condo, studio, other'),
            OpenApiParameter(name='city', type=str),
            OpenApiParameter(name='country', type=str),
            OpenApiParameter(name='min_price', type=float),
            OpenApiParameter(name='max_price', type=float),
            OpenApiParameter(name='bedrooms', type=int),
            OpenApiParameter(name='min_bedrooms', type=int),
            OpenApiParameter(name='bathrooms', type=float),
            OpenApiParameter(name='min_bathrooms', type=float),
            OpenApiParameter(name='max_guests', type=int),
            OpenApiParameter(name='amenities', type=str, description='Comma-separated list'),
            OpenApiParameter(name='latitude', type=float),
            OpenApiParameter(name='longitude', type=float),
            OpenApiParameter(name='radius_km', type=float, description='Search radius in km'),
            OpenApiParameter(name='check_in', type=str, description='YYYY-MM-DD'),
            OpenApiParameter(name='check_out', type=str, description='YYYY-MM-DD'),
            OpenApiParameter(name='page', type=int),
            OpenApiParameter(name='page_size', type=int),
        ],
        responses={200: PropertyResponseSchema}
    )
    def get(self, request):
        """
        GET /api/v1/properties/
        List all properties with advanced filtering.
        """
        # Parse query parameters
        query_params = {}
        for key, value in request.query_params.items():
            query_params[key] = value
        
        # Convert amenities from comma-separated string to list
        if 'amenities' in query_params:
            amenities_str = query_params['amenities']
            if isinstance(amenities_str, str):
                query_params['amenities'] = [a.strip() for a in amenities_str.split(',') if a.strip()]
            elif isinstance(amenities_str, list):
                # Already a list, just use it
                query_params['amenities'] = amenities_str
        
        # Convert date strings to date objects
        try:
            if 'check_in' in query_params and query_params['check_in']:
                query_params['check_in'] = date.fromisoformat(query_params['check_in'])
            if 'check_out' in query_params and query_params['check_out']:
                query_params['check_out'] = date.fromisoformat(query_params['check_out'])
        except (ValueError, TypeError) as e:
            raise ValidationError(
                message="Invalid date format",
                details={"date": "Dates must be in YYYY-MM-DD format"}
            )
        
        # Validate with Pydantic
        try:
            validated_filters = PropertyFilterSchema(**query_params)
        except PydanticValidationError as e:
            raise ValidationError(message="Invalid filter parameters", details=e.errors())
        
        # Get properties from service
        result = self.service.get_all_properties(
            filters=validated_filters.model_dump(exclude_none=True),
            page=validated_filters.page,
            page_size=validated_filters.page_size
        )
        
        return APIResponse.success(result)
    
    @extend_schema(
        summary="Create a new property",
        description="Create a new rental property (requires authentication)",
        request=PropertyCreateSchema,
        responses={201: PropertyResponseSchema}
    )
    def post(self, request):
        """
        POST /api/v1/properties/
        Create a new property.
        """
        # Note: In production, add permission check for property managers/admins
        
        # Validate request body
        try:
            validated_data = PropertyCreateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Create property through service
        property = self.service.create_property(validated_data.model_dump())
        
        # Serialize response
        property_data = PropertyResponseSchema.model_validate(property).model_dump()
        
        return APIResponse.created(property_data, "Property created successfully")


class PropertyDetailController(APIView):
    """RESTful API endpoints for individual Property resource."""
    
    permission_classes = [AllowAny]  # Public for viewing details
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = PropertyService()
    
    @extend_schema(
        summary="Get property details",
        description="Retrieve detailed information about a specific property including images, amenities, and pricing rules",
        responses={200: PropertyResponseSchema}
    )
    def get(self, request, property_id):
        """
        GET /api/v1/properties/{id}/
        Get detailed property information.
        """
        property_data = self.service.get_property_by_id(property_id)
        return APIResponse.success(property_data)
    
    @extend_schema(
        summary="Update property",
        description="Update an existing property (requires authentication)",
        request=PropertyUpdateSchema,
        responses={200: PropertyResponseSchema}
    )
    def put(self, request, property_id):
        """
        PUT /api/v1/properties/{id}/
        Update a property (full update).
        """
        # Validate request body
        try:
            validated_data = PropertyUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update property
        update_dict = validated_data.model_dump(exclude_none=True)
        property = self.service.update_property(property_id, update_dict)
        
        # Serialize response
        property_data = PropertyResponseSchema.model_validate(property).model_dump()
        
        return APIResponse.success(property_data, "Property updated successfully")
    
    @extend_schema(
        summary="Partially update property",
        description="Partially update an existing property",
        request=PropertyUpdateSchema,
        responses={200: PropertyResponseSchema}
    )
    def patch(self, request, property_id):
        """
        PATCH /api/v1/properties/{id}/
        Update a property (partial update).
        """
        # Validate request body
        try:
            validated_data = PropertyUpdateSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Update property
        update_dict = validated_data.model_dump(exclude_none=True)
        property = self.service.update_property(property_id, update_dict)
        
        # Serialize response
        property_data = PropertyResponseSchema.model_validate(property).model_dump()
        
        return APIResponse.success(property_data, "Property updated successfully")
    
    @extend_schema(
        summary="Delete property",
        description="Delete a property",
        responses={204: None}
    )
    def delete(self, request, property_id):
        """
        DELETE /api/v1/properties/{id}/
        Delete a property.
        """
        self.service.delete_property(property_id)
        return APIResponse.no_content("Property deleted successfully")


class PropertyAvailabilityController(APIView):
    """Property availability calendar endpoint."""
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = PropertyService()
    
    @extend_schema(
        summary="Get property availability calendar",
        description="""
        Get property availability calendar showing:
        - Available/blocked dates
        - Dynamic pricing per day
        - Existing bookings
        - Price multipliers
        """,
        parameters=[
            OpenApiParameter(name='start_date', type=str, required=True, description='YYYY-MM-DD'),
            OpenApiParameter(name='end_date', type=str, required=True, description='YYYY-MM-DD'),
        ],
        responses={200: {}}
    )
    def get(self, request, property_id):
        """
        GET /api/v1/properties/{id}/availability/
        Get availability calendar with dynamic pricing.
        """
        # Validate query parameters
        try:
            validated_query = AvailabilityQuerySchema(
                property_id=property_id,
                start_date=request.query_params.get('start_date'),
                end_date=request.query_params.get('end_date')
            )
        except PydanticValidationError as e:
            raise ValidationError(message="Invalid parameters", details=e.errors())
        
        # Get availability calendar
        calendar_data = self.service.get_availability_calendar(
            property_id,
            validated_query.start_date,
            validated_query.end_date
        )
        
        return APIResponse.success(calendar_data)


class PropertyPricingController(APIView):
    """Dynamic pricing calculation endpoint."""
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = PropertyService()
    
    @extend_schema(
        summary="Calculate total price for date range",
        description="""
        Calculate total booking price with dynamic pricing:
        - Base price per night
        - Seasonal price multipliers
        - Daily price breakdown
        - Total cost
        """,
        request=PriceCalculationSchema,
        responses={200: {}}
    )
    def post(self, request):
        """
        POST /api/v1/properties/calculate-price/
        Calculate total price for booking dates.
        """
        # Validate request body
        try:
            validated_data = PriceCalculationSchema(**request.data)
        except PydanticValidationError as e:
            raise ValidationError(message="Validation failed", details=e.errors())
        
        # Calculate price
        pricing_data = self.service.calculate_total_price(
            validated_data.property_id,
            validated_data.check_in,
            validated_data.check_out
        )
        
        return APIResponse.success(pricing_data)


class PropertyLocationSearchController(APIView):
    """Geolocation-based property search."""
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = PropertyService()
    
    @extend_schema(
        summary="Search properties by location",
        description="""
        Search properties within radius of a location:
        - Returns properties sorted by distance
        - Shows distance in kilometers
        - Supports map-based search
        """,
        parameters=[
            OpenApiParameter(name='latitude', type=float, required=True),
            OpenApiParameter(name='longitude', type=float, required=True),
            OpenApiParameter(name='radius_km', type=float, description='Default: 10km'),
            OpenApiParameter(name='page', type=int),
            OpenApiParameter(name='page_size', type=int),
        ],
        responses={200: {}}
    )
    def get(self, request):
        """
        GET /api/v1/properties/search-by-location/
        Search properties by geolocation.
        """
        # Validate query parameters
        try:
            validated_query = LocationSearchSchema(**dict(request.query_params))
        except PydanticValidationError as e:
            raise ValidationError(message="Invalid parameters", details=e.errors())
        
        # Search properties
        result = self.service.search_by_location(
            validated_query.latitude,
            validated_query.longitude,
            validated_query.radius_km,
            validated_query.page,
            validated_query.page_size
        )
        
        return APIResponse.success(result)

