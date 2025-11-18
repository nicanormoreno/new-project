"""
Unit tests for models.
"""
import pytest
from decimal import Decimal
from datetime import date, timedelta
from apps.core.models import Property, PropertyAmenity, PropertyImage, PricingRule, Booking


@pytest.mark.django_db
class TestPropertyModel:
    """Test cases for Property model."""
    
    def test_create_property(self):
        """Test creating a property."""
        property = Property.objects.create(
            name="Luxury Villa",
            description="Beautiful villa with ocean view",
            property_type="villa",
            address="123 Beach Road",
            city="Miami",
            country="USA",
            latitude=25.7617,
            longitude=-80.1918,
            bedrooms=3,
            bathrooms=2.5,
            max_guests=6,
            base_price_per_night=Decimal('250.00'),
            currency="USD"
        )
        
        assert property.id is not None
        assert property.name == "Luxury Villa"
        assert property.bedrooms == 3
        assert str(property) == "Luxury Villa"
    
    def test_property_with_amenities(self):
        """Test property with amenities."""
        property = Property.objects.create(
            name="Test Property",
            property_type="apartment",
            address="456 Main St",
            city="New York",
            country="USA",
            latitude=40.7128,
            longitude=-74.0060,
            bedrooms=2,
            bathrooms=1,
            max_guests=4,
            base_price_per_night=Decimal('150.00')
        )
        
        PropertyAmenity.objects.create(property=property, amenity="WiFi")
        PropertyAmenity.objects.create(property=property, amenity="Pool")
        
        assert property.amenities.count() == 2


@pytest.mark.django_db
class TestBookingModel:
    """Test cases for Booking model."""
    
    def test_create_booking(self):
        """Test creating a booking."""
        property = Property.objects.create(
            name="Test Property",
            property_type="apartment",
            address="789 Test St",
            city="Boston",
            country="USA",
            latitude=42.3601,
            longitude=-71.0589,
            bedrooms=1,
            bathrooms=1,
            max_guests=2,
            base_price_per_night=Decimal('100.00')
        )
        
        check_in = date.today()
        check_out = check_in + timedelta(days=3)
        
        booking = Booking.objects.create(
            property=property,
            check_in=check_in,
            check_out=check_out,
            guest_name="John Doe",
            guest_email="john@example.com",
            total_price=Decimal('300.00'),
            status="confirmed"
        )
        
        assert booking.id is not None
        assert booking.duration_nights == 3
        assert booking.status == "confirmed"

