"""
Map controller for property visualization.
Provides clustered data for map rendering.
"""
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from pydantic import ValidationError as PydanticValidationError, BaseModel, Field
from drf_spectacular.utils import extend_schema, OpenApiParameter
from typing import Optional
from datetime import date

from apps.core.services.map_service import MapService
from apps.core.validators.property_validator import PropertyFilterSchema
from apps.core.utils.response import APIResponse
from apps.core.utils.exceptions import ValidationError


class MapBoundsSchema(BaseModel):
    """Schema for map bounds."""
    north: float = Field(..., ge=-90, le=90)
    south: float = Field(..., ge=-90, le=90)
    east: float = Field(..., ge=-180, le=180)
    west: float = Field(..., ge=-180, le=180)
    
    class Config:
        str_strip_whitespace = True


class MapViewController(APIView):
    """
    Map view endpoint for clustered property visualization.
    Returns clusters and markers based on zoom level.
    """
    
    permission_classes = [AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = MapService()
    
    @extend_schema(
        summary="Get properties for map view with clustering",
        description="""
        Returns clustered property data optimized for map visualization.
        
        **How Clustering Works:**
        - Zoom 1-6: Large clusters (world/continent view)
        - Zoom 7-10: Medium clusters (country/state view)
        - Zoom 11-14: Small clusters (city view)
        - Zoom 15+: Individual markers (street level)
        
        **Features:**
        - Automatic clustering based on zoom level
        - All filters from /properties/ endpoint supported
        - Optimized response (only essential data for maps)
        - Bounds filtering for visible area only
        - No pagination (returns all matching properties)
        
        **Response Types:**
        - **Clusters**: Groups of nearby properties with aggregate data
        - **Markers**: Individual properties with position and basic info
        
        **Use Cases:**
        - Interactive map with markers
        - Google Maps / Mapbox / Leaflet integration
        - Dynamic marker visibility on zoom
        - Cluster expansion on click
        """,
        parameters=[
            OpenApiParameter(name='zoom', type=int, required=True, description='Map zoom level (1-20)'),
            OpenApiParameter(name='north', type=float, description='Map bounds - north latitude'),
            OpenApiParameter(name='south', type=float, description='Map bounds - south latitude'),
            OpenApiParameter(name='east', type=float, description='Map bounds - east longitude'),
            OpenApiParameter(name='west', type=float, description='Map bounds - west longitude'),
            # All property filters
            OpenApiParameter(name='property_type', type=str),
            OpenApiParameter(name='city', type=str),
            OpenApiParameter(name='country', type=str),
            OpenApiParameter(name='min_price', type=float),
            OpenApiParameter(name='max_price', type=float),
            OpenApiParameter(name='bedrooms', type=int),
            OpenApiParameter(name='min_bedrooms', type=int),
            OpenApiParameter(name='bathrooms', type=float),
            OpenApiParameter(name='max_guests', type=int),
            OpenApiParameter(name='amenities', type=str, description='Comma-separated'),
            OpenApiParameter(name='check_in', type=str, description='YYYY-MM-DD'),
            OpenApiParameter(name='check_out', type=str, description='YYYY-MM-DD'),
        ],
        responses={200: {}}
    )
    def get(self, request):
        """
        GET /api/v1/properties/map-view/
        Get clustered properties for map visualization.
        """
        # Get zoom level (required)
        zoom_level = request.query_params.get('zoom')
        if not zoom_level:
            raise ValidationError(
                message="Zoom level is required",
                details={"zoom": "Query parameter 'zoom' is required (1-20)"}
            )
        
        try:
            zoom_level = int(zoom_level)
            if zoom_level < 1 or zoom_level > 20:
                raise ValueError("Zoom must be between 1 and 20")
        except ValueError:
            raise ValidationError(
                message="Invalid zoom level",
                details={"zoom": "Zoom level must be an integer between 1 and 20"}
            )
        
        # Parse map bounds (optional)
        bounds = None
        bounds_params = ['north', 'south', 'east', 'west']
        has_any_bounds = any(param in request.query_params for param in bounds_params)
        
        if has_any_bounds:
            # Check if all bounds are provided
            missing_params = [p for p in bounds_params if p not in request.query_params]
            if missing_params:
                raise ValidationError(
                    message="Incomplete map bounds",
                    details={
                        "bounds": f"When providing bounds, all parameters are required: {', '.join(missing_params)} missing"
                    }
                )
            
            try:
                # Parse values
                north = float(request.query_params['north'])
                south = float(request.query_params['south'])
                east = float(request.query_params['east'])
                west = float(request.query_params['west'])
                
                # AUTO-CORRECTION: Fix out-of-range values by clamping to valid ranges
                # This prevents errors and makes the API more forgiving
                # Examples:
                #   north=95 → 90 (max latitude)
                #   south=-100 → -90 (min latitude)
                #   east=200 → 180 (max longitude)
                
                # Latitude must be between -90 and 90
                north = max(-90.0, min(90.0, north))
                south = max(-90.0, min(90.0, south))
                
                # Longitude must be between -180 and 180
                east = max(-180.0, min(180.0, east))
                west = max(-180.0, min(180.0, west))
                
                # AUTO-CORRECTION: Fix illogical bounds (north <= south)
                # This handles cases where coordinates are accidentally swapped
                if north <= south:
                    # Swap them if they're inverted
                    if north < south:
                        north, south = south, north
                    else:
                        # If they're equal, create a small buffer (0.1 degrees)
                        # This ensures there's always a valid search area
                        north += 0.1
                        south -= 0.1
                        # Ensure we don't go out of bounds after adjustment
                        north = min(90.0, north)
                        south = max(-90.0, south)
                
                bounds_data = {
                    'north': north,
                    'south': south,
                    'east': east,
                    'west': west
                }
                
                bounds = bounds_data
                
            except (ValueError, TypeError) as e:
                raise ValidationError(
                    message="Invalid map bounds",
                    details={"bounds": f"Latitude/longitude values must be valid numbers: {str(e)}"}
                )
        
        # Parse filters (same as properties list endpoint)
        query_params = {}
        for key, value in request.query_params.items():
            if key not in ['zoom', 'north', 'south', 'east', 'west']:
                query_params[key] = value
        
        # Convert amenities from comma-separated string to list
        if 'amenities' in query_params:
            amenities_str = query_params['amenities']
            if isinstance(amenities_str, str):
                query_params['amenities'] = [a.strip() for a in amenities_str.split(',') if a.strip()]
        
        # Convert date strings to date objects
        try:
            if 'check_in' in query_params and query_params['check_in']:
                query_params['check_in'] = date.fromisoformat(query_params['check_in'])
            if 'check_out' in query_params and query_params['check_out']:
                query_params['check_out'] = date.fromisoformat(query_params['check_out'])
        except (ValueError, TypeError):
            raise ValidationError(
                message="Invalid date format",
                details={"date": "Dates must be in YYYY-MM-DD format"}
            )
        
        # Get map data with clustering
        result = self.service.get_map_data(
            filters=query_params if query_params else None,
            zoom_level=zoom_level,
            bounds=bounds
        )
        
        return APIResponse.success(result)

