"""
Business logic for Property operations.
Handles property management, filtering, and geolocation search.
"""
from typing import Optional, Dict, Any, List
from django.core.paginator import Paginator
from decimal import Decimal
from datetime import date, timedelta

from apps.core.repositories.property_repository import (
    PropertyRepository,
    BookingRepository,
    PricingRuleRepository
)
from apps.core.models import Property
from apps.core.utils.exceptions import (
    NotFoundError,
    ConflictError,
    BadRequestError
)


class PropertyService:
    """Service layer for Property business logic."""
    
    def __init__(self):
        self.repository = PropertyRepository()
        self.booking_repository = BookingRepository()
        self.pricing_repository = PricingRuleRepository()
    
    def get_all_properties(
        self,
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        Get paginated list of properties with filters.
        Supports property type, price range, bedrooms, bathrooms, amenities, location.
        """
        # Start with base queryset
        queryset = self.repository.get_all(filters)
        
        # Apply amenity filters if provided
        if filters and 'amenities' in filters and filters['amenities']:
            queryset = self.repository.filter_by_amenities(queryset, filters['amenities'])
        
        # Apply geolocation filter if provided
        if filters and all(k in filters for k in ['latitude', 'longitude', 'radius_km']):
            queryset = self.repository.filter_by_location(
                filters['latitude'],
                filters['longitude'],
                filters['radius_km']
            )
        
        # Filter by availability if dates provided
        if filters and 'check_in' in filters and 'check_out' in filters:
            available_properties = []
            for property in queryset:
                if self.booking_repository.check_availability(
                    property.id,
                    filters['check_in'],
                    filters['check_out']
                ):
                    available_properties.append(property.id)
            queryset = queryset.filter(id__in=available_properties)
        
        # Paginate results
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)
        
        # Enrich properties with additional data
        enriched_properties = []
        for property in page_obj.object_list:
            property_dict = self._enrich_property(property, filters)
            enriched_properties.append(property_dict)
        
        return {
            'properties': enriched_properties,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'total_items': paginator.count,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous()
            }
        }
    
    def _enrich_property(self, property: Property, filters: Optional[Dict] = None) -> Dict[str, Any]:
        """Enrich property with images, amenities, and dynamic pricing."""
        property_dict = {
            'id': property.id,
            'name': property.name,
            'description': property.description,
            'property_type': property.property_type,
            'address': property.address,
            'city': property.city,
            'country': property.country,
            'latitude': property.latitude,
            'longitude': property.longitude,
            'bedrooms': property.bedrooms,
            'bathrooms': property.bathrooms,
            'max_guests': property.max_guests,
            'base_price_per_night': str(property.base_price_per_night),
            'currency': property.currency,
            'created_at': property.created_at.isoformat(),
            'updated_at': property.updated_at.isoformat(),
        }
        
        # Add images
        images = list(property.images.values('id', 'image_url', 'is_primary'))
        property_dict['images'] = images
        property_dict['primary_image'] = next(
            (img for img in images if img['is_primary']),
            images[0] if images else None
        )
        
        # Add amenities
        amenities = list(property.amenities.values_list('amenity', flat=True))
        property_dict['amenities'] = amenities
        
        # Add distance if geolocation search was used
        if hasattr(property, 'distance_km'):
            property_dict['distance_km'] = property.distance_km
        
        # Add dynamic pricing if dates provided
        if filters and 'check_in' in filters and 'check_out' in filters:
            pricing = self.calculate_total_price(
                property.id,
                filters['check_in'],
                filters['check_out']
            )
            property_dict['pricing'] = pricing
        
        return property_dict
    
    def get_property_by_id(self, property_id: int) -> Dict[str, Any]:
        """
        Get detailed property information by ID.
        Includes images, amenities, and pricing rules.
        """
        property = self.repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        property_dict = self._enrich_property(property)
        
        # Add pricing rules
        pricing_rules = list(property.pricing_rules.values(
            'id', 'start_date', 'end_date', 'price_multiplier'
        ))
        property_dict['pricing_rules'] = pricing_rules
        
        return property_dict
    
    def create_property(self, property_data: Dict[str, Any]) -> Property:
        """Create a new property."""
        return self.repository.create(property_data)
    
    def update_property(self, property_id: int, update_data: Dict[str, Any]) -> Property:
        """Update an existing property."""
        property = self.repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        return self.repository.update(property, update_data)
    
    def delete_property(self, property_id: int) -> None:
        """Delete a property."""
        property = self.repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        self.repository.delete(property)
    
    def search_by_location(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 10,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        Search properties by location within radius.
        Returns properties sorted by distance.
        """
        queryset = self.repository.filter_by_location(latitude, longitude, radius_km)
        
        # Sort by distance
        properties_list = list(queryset)
        properties_list.sort(key=lambda p: p.distance_km if hasattr(p, 'distance_km') else float('inf'))
        
        # Manual pagination
        start = (page - 1) * page_size
        end = start + page_size
        paginated_properties = properties_list[start:end]
        
        enriched_properties = [self._enrich_property(p) for p in paginated_properties]
        
        return {
            'properties': enriched_properties,
            'search_center': {
                'latitude': latitude,
                'longitude': longitude,
                'radius_km': radius_km
            },
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': (len(properties_list) + page_size - 1) // page_size,
                'total_items': len(properties_list),
                'has_next': end < len(properties_list),
                'has_previous': page > 1
            }
        }
    
    def calculate_total_price(
        self,
        property_id: int,
        check_in: date,
        check_out: date
    ) -> Dict[str, Any]:
        """
        Calculate total price for booking with dynamic pricing.
        Applies pricing rules and seasonal adjustments.
        """
        property = self.repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        if check_out <= check_in:
            raise BadRequestError("Check-out date must be after check-in date")
        
        num_nights = (check_out - check_in).days
        base_price = property.base_price_per_night
        
        # Calculate price for each night with applicable rules
        daily_prices = []
        current_date = check_in
        total_price = Decimal('0.00')
        
        while current_date < check_out:
            # Check for pricing rule on this date
            rule = self.pricing_repository.get_applicable_rule(property_id, current_date)
            
            if rule:
                multiplier = rule.price_multiplier
                daily_price = base_price * multiplier
            else:
                multiplier = Decimal('1.0')
                daily_price = base_price
            
            daily_prices.append({
                'date': current_date.isoformat(),
                'base_price': str(base_price),
                'multiplier': str(multiplier),
                'price': str(daily_price)
            })
            
            total_price += daily_price
            current_date += timedelta(days=1)
        
        return {
            'property_id': property_id,
            'check_in': check_in.isoformat(),
            'check_out': check_out.isoformat(),
            'num_nights': num_nights,
            'base_price_per_night': str(base_price),
            'currency': property.currency,
            'daily_prices': daily_prices,
            'total_price': str(total_price),
            'average_per_night': str(total_price / num_nights)
        }
    
    def get_availability_calendar(
        self,
        property_id: int,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """
        Get availability calendar for a property.
        Shows available and blocked dates.
        """
        property = self.repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        # Get blocked dates
        blocked_dates = self.booking_repository.get_blocked_dates(
            property_id,
            start_date,
            end_date
        )
        
        # Build calendar
        calendar = []
        current_date = start_date
        
        while current_date <= end_date:
            is_available = self.booking_repository.check_availability(
                property_id,
                current_date,
                current_date + timedelta(days=1)
            )
            
            # Get pricing for this date
            rule = self.pricing_repository.get_applicable_rule(property_id, current_date)
            if rule:
                price = property.base_price_per_night * rule.price_multiplier
                multiplier = rule.price_multiplier
            else:
                price = property.base_price_per_night
                multiplier = Decimal('1.0')
            
            calendar.append({
                'date': current_date.isoformat(),
                'available': is_available,
                'price': str(price),
                'base_price': str(property.base_price_per_night),
                'multiplier': str(multiplier),
                'currency': property.currency
            })
            
            current_date += timedelta(days=1)
        
        return {
            'property_id': property_id,
            'property_name': property.name,
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'calendar': calendar,
            'blocked_periods': [
                {
                    'check_in': booking['check_in'].isoformat(),
                    'check_out': booking['check_out'].isoformat(),
                    'status': booking['status']
                }
                for booking in blocked_dates
            ]
        }

