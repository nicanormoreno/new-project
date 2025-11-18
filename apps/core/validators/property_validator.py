"""
Pydantic validators for Property models.
Validates all property-related requests.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


class PropertyCreateSchema(BaseModel):
    """Schema for creating a property."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    property_type: str = Field(..., description="Type: apartment, house, villa, condo, studio, other")
    address: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=100)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    bedrooms: int = Field(..., ge=0)
    bathrooms: float = Field(..., ge=0)
    max_guests: int = Field(..., ge=1)
    base_price_per_night: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default='USD', max_length=3)
    
    @validator('property_type')
    def validate_property_type(cls, v):
        allowed_types = ['apartment', 'house', 'villa', 'condo', 'studio', 'other']
        if v.lower() not in allowed_types:
            raise ValueError(f'Property type must be one of: {", ".join(allowed_types)}')
        return v.lower()
    
    class Config:
        str_strip_whitespace = True


class PropertyUpdateSchema(BaseModel):
    """Schema for updating a property."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    property_type: Optional[str] = None
    address: Optional[str] = Field(None, min_length=1, max_length=500)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    bedrooms: Optional[int] = Field(None, ge=0)
    bathrooms: Optional[float] = Field(None, ge=0)
    max_guests: Optional[int] = Field(None, ge=1)
    base_price_per_night: Optional[Decimal] = Field(None, gt=0)
    currency: Optional[str] = Field(None, max_length=3)
    
    class Config:
        str_strip_whitespace = True


class PropertyResponseSchema(BaseModel):
    """Schema for property response."""
    id: int
    name: str
    description: Optional[str]
    property_type: str
    address: str
    city: str
    country: str
    latitude: float
    longitude: float
    bedrooms: int
    bathrooms: float
    max_guests: int
    base_price_per_night: Decimal
    currency: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PropertyFilterSchema(BaseModel):
    """Schema for filtering properties."""
    property_type: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    min_price: Optional[Decimal] = Field(None, ge=0)
    max_price: Optional[Decimal] = Field(None, ge=0)
    bedrooms: Optional[int] = Field(None, ge=0)
    min_bedrooms: Optional[int] = Field(None, ge=0)
    bathrooms: Optional[float] = Field(None, ge=0)
    min_bathrooms: Optional[float] = Field(None, ge=0)
    max_guests: Optional[int] = Field(None, ge=1)
    amenities: Optional[List[str]] = None
    # Geolocation filters
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: Optional[float] = Field(None, gt=0, description="Search radius in kilometers")
    # Date filters
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    # Pagination
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
    
    @validator('max_price')
    def validate_price_range(cls, v, values):
        if v is not None and 'min_price' in values and values['min_price'] is not None:
            if v < values['min_price']:
                raise ValueError('max_price must be greater than min_price')
        return v
    
    @validator('check_out')
    def validate_date_range(cls, v, values):
        if v is not None and 'check_in' in values and values['check_in'] is not None:
            if v <= values['check_in']:
                raise ValueError('check_out must be after check_in')
        return v
    
    class Config:
        str_strip_whitespace = True


class BookingCreateSchema(BaseModel):
    """Schema for creating a booking."""
    property_id: int = Field(..., gt=0)
    check_in: date
    check_out: date
    guest_name: str = Field(..., min_length=1, max_length=255)
    guest_email: str = Field(..., min_length=1, max_length=255)
    
    @validator('check_out')
    def validate_dates(cls, v, values):
        if 'check_in' in values:
            if v <= values['check_in']:
                raise ValueError('check_out must be after check_in')
            if values['check_in'] < date.today():
                raise ValueError('check_in cannot be in the past')
            if (v - values['check_in']).days > 90:
                raise ValueError('Maximum booking duration is 90 days')
        return v
    
    @validator('guest_name')
    def validate_guest_name(cls, v):
        if not v.replace(' ', '').replace('-', '').isalpha():
            raise ValueError('Guest name must contain only letters, spaces, and hyphens')
        return v.strip()
    
    class Config:
        str_strip_whitespace = True


class BookingUpdateSchema(BaseModel):
    """Schema for updating a booking."""
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    guest_name: Optional[str] = Field(None, min_length=1, max_length=255)
    guest_email: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[str] = Field(None, description="pending, confirmed, cancelled, completed")
    
    @validator('status')
    def validate_status(cls, v):
        if v is not None:
            allowed_statuses = ['pending', 'confirmed', 'cancelled', 'completed']
            if v.lower() not in allowed_statuses:
                raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
            return v.lower()
        return v
    
    class Config:
        str_strip_whitespace = True


class BookingResponseSchema(BaseModel):
    """Schema for booking response."""
    id: int
    property_id: int
    check_in: date
    check_out: date
    guest_name: str
    guest_email: str
    total_price: Optional[Decimal]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class AvailabilityQuerySchema(BaseModel):
    """Schema for checking property availability."""
    property_id: int = Field(..., gt=0)
    start_date: date
    end_date: date
    
    @validator('end_date')
    def validate_dates(cls, v, values):
        if 'start_date' in values:
            if v <= values['start_date']:
                raise ValueError('end_date must be after start_date')
            if (v - values['start_date']).days > 365:
                raise ValueError('Maximum date range is 365 days')
        return v
    
    class Config:
        str_strip_whitespace = True


class PriceCalculationSchema(BaseModel):
    """Schema for price calculation request."""
    property_id: int = Field(..., gt=0)
    check_in: date
    check_out: date
    
    @validator('check_out')
    def validate_dates(cls, v, values):
        if 'check_in' in values and v <= values['check_in']:
            raise ValueError('check_out must be after check_in')
        return v
    
    class Config:
        str_strip_whitespace = True


class LocationSearchSchema(BaseModel):
    """Schema for location-based search."""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(default=10, gt=0, le=100)
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
    
    class Config:
        str_strip_whitespace = True

