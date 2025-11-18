"""
Repository pattern for Property models.
All database operations for properties, bookings, etc.
"""
from typing import Optional, List, Dict, Any
from django.db.models import QuerySet, Q
from datetime import date, datetime
from decimal import Decimal
import math

from apps.core.models import (
    Property,
    PropertyAmenity,
    PropertyImage,
    PricingRule,
    Booking
)


class PropertyRepository:
    """Repository for Property database operations."""
    
    @staticmethod
    def get_all(filters: Optional[Dict[str, Any]] = None) -> QuerySet[Property]:
        """Get all properties with optional filters."""
        queryset = Property.objects.all()
        
        if filters:
            # Property type filter
            if 'property_type' in filters and filters['property_type']:
                queryset = queryset.filter(property_type=filters['property_type'])
            
            # Location filters
            if 'city' in filters and filters['city']:
                queryset = queryset.filter(city__icontains=filters['city'])
            
            if 'country' in filters and filters['country']:
                queryset = queryset.filter(country__icontains=filters['country'])
            
            # Price filters
            if 'min_price' in filters and filters['min_price']:
                queryset = queryset.filter(base_price_per_night__gte=filters['min_price'])
            
            if 'max_price' in filters and filters['max_price']:
                queryset = queryset.filter(base_price_per_night__lte=filters['max_price'])
            
            # Bedroom filters
            if 'bedrooms' in filters and filters['bedrooms']:
                queryset = queryset.filter(bedrooms=filters['bedrooms'])
            
            if 'min_bedrooms' in filters and filters['min_bedrooms']:
                queryset = queryset.filter(bedrooms__gte=filters['min_bedrooms'])
            
            # Bathroom filters
            if 'bathrooms' in filters and filters['bathrooms']:
                queryset = queryset.filter(bathrooms__gte=filters['bathrooms'])
            
            if 'min_bathrooms' in filters and filters['min_bathrooms']:
                queryset = queryset.filter(bathrooms__gte=filters['min_bathrooms'])
            
            # Max guests filter
            if 'max_guests' in filters and filters['max_guests']:
                queryset = queryset.filter(max_guests__gte=filters['max_guests'])
        
        return queryset
    
    @staticmethod
    def get_by_id(property_id: int) -> Optional[Property]:
        """Get property by ID."""
        try:
            return Property.objects.prefetch_related(
                'amenities', 'images', 'pricing_rules'
            ).get(id=property_id)
        except Property.DoesNotExist:
            return None
    
    @staticmethod
    def create(property_data: Dict[str, Any]) -> Property:
        """Create a new property."""
        property = Property(**property_data)
        property.save()
        return property
    
    @staticmethod
    def update(property: Property, update_data: Dict[str, Any]) -> Property:
        """Update an existing property."""
        for key, value in update_data.items():
            if value is not None:
                setattr(property, key, value)
        property.save()
        return property
    
    @staticmethod
    def delete(property: Property) -> None:
        """Delete a property."""
        property.delete()
    
    @staticmethod
    def filter_by_amenities(queryset: QuerySet[Property], amenities: List[str]) -> QuerySet[Property]:
        """Filter properties by amenities."""
        for amenity in amenities:
            queryset = queryset.filter(amenities__amenity__icontains=amenity)
        return queryset.distinct()
    
    @staticmethod
    def filter_by_location(latitude: float, longitude: float, radius_km: float) -> QuerySet[Property]:
        """
        Filter properties by location (within radius).
        Uses Haversine formula for distance calculation.
        """
        # Convert radius from km to degrees (approximate)
        # 1 degree ≈ 111 km
        degree_radius = radius_km / 111.0
        
        # Bounding box filter (performance optimization)
        queryset = Property.objects.filter(
            latitude__gte=latitude - degree_radius,
            latitude__lte=latitude + degree_radius,
            longitude__gte=longitude - degree_radius,
            longitude__lte=longitude + degree_radius
        )
        
        # Filter by actual distance using Python (for precise results)
        filtered_properties = []
        for property in queryset:
            distance = PropertyRepository.calculate_distance(
                latitude, longitude,
                property.latitude, property.longitude
            )
            if distance <= radius_km:
                property.distance_km = round(distance, 2)
                filtered_properties.append(property.id)
        
        # Return queryset with properties within radius
        return Property.objects.filter(id__in=filtered_properties)
    
    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two points using Haversine formula.
        Returns distance in kilometers.
        """
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) *
             math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c
        return distance


class BookingRepository:
    """Repository for Booking database operations."""
    
    @staticmethod
    def get_all(filters: Optional[Dict[str, Any]] = None) -> QuerySet[Booking]:
        """Get all bookings with optional filters."""
        queryset = Booking.objects.select_related('property').all()
        
        if filters:
            if 'property_id' in filters and filters['property_id']:
                queryset = queryset.filter(property_id=filters['property_id'])
            
            if 'status' in filters and filters['status']:
                queryset = queryset.filter(status=filters['status'])
            
            if 'guest_email' in filters and filters['guest_email']:
                queryset = queryset.filter(guest_email=filters['guest_email'])
        
        return queryset
    
    @staticmethod
    def get_by_id(booking_id: int) -> Optional[Booking]:
        """Get booking by ID."""
        try:
            return Booking.objects.select_related('property').get(id=booking_id)
        except Booking.DoesNotExist:
            return None
    
    @staticmethod
    def create(booking_data: Dict[str, Any]) -> Booking:
        """Create a new booking."""
        booking = Booking(**booking_data)
        booking.save()
        return booking
    
    @staticmethod
    def update(booking: Booking, update_data: Dict[str, Any]) -> Booking:
        """Update an existing booking."""
        for key, value in update_data.items():
            if value is not None:
                setattr(booking, key, value)
        booking.save()
        return booking
    
    @staticmethod
    def delete(booking: Booking) -> None:
        """Delete a booking."""
        booking.delete()
    
    @staticmethod
    def check_availability(property_id: int, check_in: date, check_out: date) -> bool:
        """
        Check if property is available for given dates.
        Returns True if available, False if there are conflicting bookings.
        """
        conflicting_bookings = Booking.objects.filter(
            property_id=property_id,
            status__in=['pending', 'confirmed']
        ).filter(
            Q(check_in__lt=check_out, check_out__gt=check_in)
        )
        
        return not conflicting_bookings.exists()
    
    @staticmethod
    def get_blocked_dates(property_id: int, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Get all blocked/unavailable dates for a property in date range."""
        bookings = Booking.objects.filter(
            property_id=property_id,
            status__in=['pending', 'confirmed'],
            check_in__lt=end_date,
            check_out__gt=start_date
        ).values('check_in', 'check_out', 'status')
        
        return list(bookings)


class PricingRuleRepository:
    """Repository for PricingRule database operations."""
    
    @staticmethod
    def get_rules_for_property(property_id: int) -> QuerySet[PricingRule]:
        """Get all pricing rules for a property."""
        return PricingRule.objects.filter(property_id=property_id)
    
    @staticmethod
    def get_applicable_rule(property_id: int, date: date) -> Optional[PricingRule]:
        """Get pricing rule applicable for a specific date."""
        try:
            return PricingRule.objects.filter(
                property_id=property_id,
                start_date__lte=date,
                end_date__gte=date
            ).first()
        except PricingRule.DoesNotExist:
            return None
    
    @staticmethod
    def create(rule_data: Dict[str, Any]) -> PricingRule:
        """Create a new pricing rule."""
        rule = PricingRule(**rule_data)
        rule.save()
        return rule
    
    @staticmethod
    def update(rule: PricingRule, update_data: Dict[str, Any]) -> PricingRule:
        """Update a pricing rule."""
        for key, value in update_data.items():
            if value is not None:
                setattr(rule, key, value)
        rule.save()
        return rule
    
    @staticmethod
    def delete(rule: PricingRule) -> None:
        """Delete a pricing rule."""
        rule.delete()

