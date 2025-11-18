"""
Business logic for Booking operations.
Handles booking creation, updates, and availability management.
"""
from typing import Optional, Dict, Any
from django.core.paginator import Paginator
from datetime import date

from apps.core.repositories.property_repository import (
    PropertyRepository,
    BookingRepository
)
from apps.core.models import Booking
from apps.core.services.property_service import PropertyService
from apps.core.utils.exceptions import (
    NotFoundError,
    ConflictError,
    BadRequestError
)


class BookingService:
    """Service layer for Booking business logic."""
    
    def __init__(self):
        self.repository = BookingRepository()
        self.property_repository = PropertyRepository()
        self.property_service = PropertyService()
    
    def get_all_bookings(
        self,
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """Get paginated list of bookings with filters."""
        queryset = self.repository.get_all(filters)
        
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)
        
        # Enrich bookings with property details
        enriched_bookings = []
        for booking in page_obj.object_list:
            booking_dict = {
                'id': booking.id,
                'property': {
                    'id': booking.property.id,
                    'name': booking.property.name,
                    'city': booking.property.city,
                    'country': booking.property.country
                },
                'check_in': booking.check_in.isoformat(),
                'check_out': booking.check_out.isoformat(),
                'num_nights': booking.duration_nights,
                'guest_name': booking.guest_name,
                'guest_email': booking.guest_email,
                'total_price': str(booking.total_price) if booking.total_price else None,
                'status': booking.status,
                'created_at': booking.created_at.isoformat()
            }
            enriched_bookings.append(booking_dict)
        
        return {
            'bookings': enriched_bookings,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'total_items': paginator.count,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous()
            }
        }
    
    def get_booking_by_id(self, booking_id: int) -> Dict[str, Any]:
        """Get detailed booking information by ID."""
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        return {
            'id': booking.id,
            'property': {
                'id': booking.property.id,
                'name': booking.property.name,
                'address': booking.property.address,
                'city': booking.property.city,
                'country': booking.property.country,
                'property_type': booking.property.property_type
            },
            'check_in': booking.check_in.isoformat(),
            'check_out': booking.check_out.isoformat(),
            'num_nights': booking.duration_nights,
            'guest_name': booking.guest_name,
            'guest_email': booking.guest_email,
            'total_price': str(booking.total_price) if booking.total_price else None,
            'status': booking.status,
            'created_at': booking.created_at.isoformat()
        }
    
    def create_booking(self, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new booking.
        Validates availability and calculates total price.
        """
        property_id = booking_data['property_id']
        check_in = booking_data['check_in']
        check_out = booking_data['check_out']
        
        # Validate property exists
        property = self.property_repository.get_by_id(property_id)
        if not property:
            raise NotFoundError(f"Property with ID {property_id} not found")
        
        # Check availability
        is_available = self.repository.check_availability(property_id, check_in, check_out)
        if not is_available:
            raise ConflictError(
                f"Property is not available for the selected dates",
                details={
                    'property_id': property_id,
                    'check_in': check_in.isoformat(),
                    'check_out': check_out.isoformat()
                }
            )
        
        # Calculate total price with dynamic pricing
        pricing = self.property_service.calculate_total_price(
            property_id,
            check_in,
            check_out
        )
        
        # Create booking with calculated price
        booking_data['total_price'] = pricing['total_price']
        booking_data['status'] = 'pending'  # Default status
        
        booking = self.repository.create(booking_data)
        
        return {
            'booking': {
                'id': booking.id,
                'property_id': booking.property_id,
                'check_in': booking.check_in.isoformat(),
                'check_out': booking.check_out.isoformat(),
                'num_nights': booking.duration_nights,
                'guest_name': booking.guest_name,
                'guest_email': booking.guest_email,
                'total_price': str(booking.total_price),
                'status': booking.status,
                'created_at': booking.created_at.isoformat()
            },
            'pricing_breakdown': pricing
        }
    
    def update_booking(self, booking_id: int, update_data: Dict[str, Any]) -> Booking:
        """
        Update an existing booking.
        Validates availability if dates are changed.
        """
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        # Prevent updates to cancelled or completed bookings
        if booking.status in ['cancelled', 'completed'] and 'status' not in update_data:
            raise BadRequestError(f"Cannot modify {booking.status} bookings")
        
        # If dates are being changed, check availability
        if 'check_in' in update_data or 'check_out' in update_data:
            new_check_in = update_data.get('check_in', booking.check_in)
            new_check_out = update_data.get('check_out', booking.check_out)
            
            # Check availability (excluding current booking)
            conflicting_bookings = Booking.objects.filter(
                property_id=booking.property_id,
                status__in=['pending', 'confirmed']
            ).filter(
                check_in__lt=new_check_out,
                check_out__gt=new_check_in
            ).exclude(id=booking_id)
            
            if conflicting_bookings.exists():
                raise ConflictError("Property is not available for the new dates")
            
            # Recalculate price if dates changed
            pricing = self.property_service.calculate_total_price(
                booking.property_id,
                new_check_in,
                new_check_out
            )
            update_data['total_price'] = pricing['total_price']
        
        return self.repository.update(booking, update_data)
    
    def cancel_booking(self, booking_id: int) -> Booking:
        """Cancel a booking."""
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        if booking.status == 'cancelled':
            raise BadRequestError("Booking is already cancelled")
        
        if booking.status == 'completed':
            raise BadRequestError("Cannot cancel completed booking")
        
        return self.repository.update(booking, {'status': 'cancelled'})
    
    def confirm_booking(self, booking_id: int) -> Booking:
        """Confirm a pending booking."""
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        if booking.status != 'pending':
            raise BadRequestError(f"Cannot confirm booking with status: {booking.status}")
        
        return self.repository.update(booking, {'status': 'confirmed'})
    
    def complete_booking(self, booking_id: int) -> Booking:
        """Mark a booking as completed."""
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        if booking.status != 'confirmed':
            raise BadRequestError(f"Can only complete confirmed bookings")
        
        if booking.check_out > date.today():
            raise BadRequestError("Cannot complete booking before check-out date")
        
        return self.repository.update(booking, {'status': 'completed'})
    
    def delete_booking(self, booking_id: int) -> None:
        """Delete a booking."""
        booking = self.repository.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking with ID {booking_id} not found")
        
        self.repository.delete(booking)

