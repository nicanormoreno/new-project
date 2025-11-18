from django.db import models
import builtins


class Property(models.Model):
    """Property model for rental properties."""
    
    PROPERTY_TYPES = [
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('condo', 'Condo'),
        ('studio', 'Studio'),
        ('other', 'Other'),
    ]
    
    CURRENCIES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('CAD', 'Canadian Dollar'),
    ]
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    property_type = models.CharField(max_length=50, choices=PROPERTY_TYPES)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    bedrooms = models.IntegerField()
    bathrooms = models.FloatField()
    max_guests = models.IntegerField()
    base_price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCIES, default='USD')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'properties'
        ordering = ['-created_at']
        verbose_name_plural = 'Properties'
        indexes = [
            models.Index(fields=['city', 'country']),
            models.Index(fields=['property_type']),
            models.Index(fields=['base_price_per_night']),
        ]
    
    def __str__(self):
        return self.name


class PropertyAmenity(models.Model):
    """Property amenities."""
    
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='amenities'
    )
    amenity = models.CharField(max_length=100)
    
    class Meta:
        db_table = 'property_amenities'
        verbose_name_plural = 'Property Amenities'
        indexes = [
            models.Index(fields=['property', 'amenity']),
        ]
    
    def __str__(self):
        return f"{self.property.name} - {self.amenity}"


class PropertyImage(models.Model):
    """Property images."""
    
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image_url = models.URLField(max_length=500)
    is_primary = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'property_images'
        ordering = ['-is_primary', 'id']
        indexes = [
            models.Index(fields=['property', 'is_primary']),
        ]
    
    def __str__(self):
        return f"{self.property.name} - Image {self.id}"


class PricingRule(models.Model):
    """Dynamic pricing rules for properties."""
    
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='pricing_rules'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    price_multiplier = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=1.0,
        help_text="Multiplier applied to base price (e.g., 1.5 for 50% increase)"
    )
    
    class Meta:
        db_table = 'pricing_rules'
        ordering = ['start_date']
        indexes = [
            models.Index(fields=['property', 'start_date', 'end_date']),
        ]
    
    def __str__(self):
        return f"{self.property.name} - {self.start_date} to {self.end_date}"


class Booking(models.Model):
    """Property bookings."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    check_in = models.DateField()
    check_out = models.DateField()
    guest_name = models.CharField(max_length=255, blank=True, null=True)
    guest_email = models.EmailField(blank=True, null=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'bookings'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['property', 'check_in', 'check_out']),
            models.Index(fields=['status']),
            models.Index(fields=['guest_email']),
        ]
    
    def __str__(self):
        return f"Booking {self.id} - {self.property.name}"
    
    def get_duration_nights(self):
        """Calculate number of nights."""
        return (self.check_out - self.check_in).days
    
    # Use builtins.property to avoid conflict with the 'property' ForeignKey field
    duration_nights = builtins.property(get_duration_nights)

