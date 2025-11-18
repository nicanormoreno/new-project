# Frontend Integration Guide - Property Rental API

Complete guide for frontend developers to integrate with the Django REST API.

---

## 📋 Table of Contents

1. [API Overview](#api-overview)
2. [Authentication](#authentication)
3. [Request/Response Format](#requestresponse-format)
4. [Properties API](#properties-api)
5. [Bookings API](#bookings-api)
6. [Users API](#users-api)
7. [Error Handling](#error-handling)
8. [Frontend Integration Examples](#frontend-integration-examples)
9. [TypeScript Interfaces](#typescript-interfaces)

---

## API Overview

**Base URL:** `http://localhost:8000/api/v1/`

**Content-Type:** `application/json`

**Authentication:** JWT Bearer Token (for protected endpoints)

---

## Authentication

### 1. User Registration

```http
POST /api/v1/users/
```

**Request Schema:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

**Response Schema:**
```json
{
  "success": true,
  "message": "User created successfully",
  "data": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "created_at": "2025-11-18T10:00:00Z",
    "updated_at": "2025-11-18T10:00:00Z"
  }
}
```

### 2. Login

```http
POST /api/v1/auth/login/
```

**Request Schema:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "is_active": true,
      "created_at": "2025-11-18T10:00:00Z",
      "updated_at": "2025-11-18T10:00:00Z"
    },
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Token Lifetime:**
- `access_token`: 60 minutes
- `refresh_token`: 7 days

### 3. Refresh Token

```http
POST /api/v1/auth/refresh/
```

**Request Schema:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### 4. Using Authentication

Add the access token to all protected requests:

```javascript
headers: {
  'Authorization': `Bearer ${accessToken}`,
  'Content-Type': 'application/json'
}
```

---

## Request/Response Format

### Success Response Format

```json
{
  "success": true,
  "message": "Operation successful",
  "data": { /* your data here */ }
}
```

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "email": "Invalid email format",
      "password": "Password must be at least 8 characters"
    }
  }
}
```

---

## Properties API

### 1. List Properties with Filters

```http
GET /api/v1/properties/
```

**Query Parameters (All Optional):**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `property_type` | string | apartment, house, villa, condo, studio | `?property_type=villa` |
| `city` | string | City name | `?city=Miami` |
| `country` | string | Country name | `?country=USA` |
| `min_price` | number | Minimum price per night | `?min_price=100` |
| `max_price` | number | Maximum price per night | `?max_price=500` |
| `bedrooms` | integer | Exact number of bedrooms | `?bedrooms=2` |
| `min_bedrooms` | integer | Minimum bedrooms | `?min_bedrooms=2` |
| `bathrooms` | number | Minimum bathrooms | `?bathrooms=1.5` |
| `min_bathrooms` | number | Minimum bathrooms | `?min_bathrooms=1` |
| `max_guests` | integer | Minimum guest capacity | `?max_guests=4` |
| `amenities` | string | Comma-separated list | `?amenities=WiFi,Pool,Parking` |
| `latitude` | number | GPS latitude | `?latitude=25.7617` |
| `longitude` | number | GPS longitude | `?longitude=-80.1918` |
| `radius_km` | number | Search radius (with lat/lng) | `?radius_km=10` |
| `check_in` | date | Check-in date (YYYY-MM-DD) | `?check_in=2025-06-01` |
| `check_out` | date | Check-out date (YYYY-MM-DD) | `?check_out=2025-06-07` |
| `page` | integer | Page number | `?page=1` |
| `page_size` | integer | Items per page (max 100) | `?page_size=20` |

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "properties": [
      {
        "id": 1,
        "name": "Luxury Beachfront Villa",
        "description": "Beautiful villa with ocean view",
        "property_type": "villa",
        "address": "123 Ocean Drive",
        "city": "Miami",
        "country": "USA",
        "latitude": 25.7617,
        "longitude": -80.1918,
        "bedrooms": 3,
        "bathrooms": 2.5,
        "max_guests": 6,
        "base_price_per_night": "250.00",
        "currency": "USD",
        "created_at": "2025-01-01T00:00:00Z",
        "updated_at": "2025-01-01T00:00:00Z",
        "images": [
          {
            "id": 1,
            "image_url": "https://example.com/image1.jpg",
            "is_primary": true
          },
          {
            "id": 2,
            "image_url": "https://example.com/image2.jpg",
            "is_primary": false
          }
        ],
        "primary_image": {
          "id": 1,
          "image_url": "https://example.com/image1.jpg",
          "is_primary": true
        },
        "amenities": ["WiFi", "Pool", "Air Conditioning", "Kitchen"],
        "distance_km": 2.5,
        "pricing": {
          "property_id": 1,
          "check_in": "2025-06-01",
          "check_out": "2025-06-07",
          "num_nights": 6,
          "total_price": "1650.00",
          "average_per_night": "275.00"
        }
      }
    ],
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total_pages": 3,
      "total_items": 52,
      "has_next": true,
      "has_previous": false
    }
  }
}
```

**Frontend Use Cases:**

```javascript
// Search properties in Miami
const response = await fetch('/api/v1/properties/?city=Miami');

// Filter by type and amenities
const response = await fetch('/api/v1/properties/?property_type=villa&amenities=Pool,WiFi');

// Filter by price range and bedrooms
const response = await fetch('/api/v1/properties/?min_price=100&max_price=300&min_bedrooms=2');

// Check availability for dates
const response = await fetch('/api/v1/properties/?check_in=2025-06-01&check_out=2025-06-07');
```

### 2. Get Property Details

```http
GET /api/v1/properties/{id}/
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "id": 1,
    "name": "Luxury Beachfront Villa",
    "description": "Beautiful villa with ocean view...",
    "property_type": "villa",
    "address": "123 Ocean Drive",
    "city": "Miami",
    "country": "USA",
    "latitude": 25.7617,
    "longitude": -80.1918,
    "bedrooms": 3,
    "bathrooms": 2.5,
    "max_guests": 6,
    "base_price_per_night": "250.00",
    "currency": "USD",
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z",
    "images": [ /* array of images */ ],
    "amenities": ["WiFi", "Pool", "Air Conditioning"],
    "pricing_rules": [
      {
        "id": 1,
        "start_date": "2025-06-15",
        "end_date": "2025-08-31",
        "price_multiplier": "1.5"
      }
    ]
  }
}
```

### 3. Search by Location (Map View)

```http
GET /api/v1/properties/search-by-location/
```

**Query Parameters:**
- `latitude` (required): GPS latitude
- `longitude` (required): GPS longitude
- `radius_km` (optional): Search radius in km (default: 10, max: 100)
- `page` (optional): Page number
- `page_size` (optional): Items per page

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "properties": [
      {
        /* property object */
        "distance_km": 0.42
      }
    ],
    "search_center": {
      "latitude": 25.7617,
      "longitude": -80.1918,
      "radius_km": 10
    },
    "pagination": { /* pagination object */ }
  }
}
```

**Frontend Use Case - Map Integration:**

```javascript
// Get user's location
navigator.geolocation.getCurrentPosition(async (position) => {
  const { latitude, longitude } = position.coords;
  
  // Search nearby properties
  const response = await fetch(
    `/api/v1/properties/search-by-location/?latitude=${latitude}&longitude=${longitude}&radius_km=5`
  );
  
  const data = await response.json();
  
  // Display properties on map
  data.data.properties.forEach(property => {
    addMarkerToMap(property.latitude, property.longitude, property);
  });
});
```

### 4. Get Availability Calendar

```http
GET /api/v1/properties/{id}/availability/
```

**Query Parameters:**
- `start_date` (required): Start date (YYYY-MM-DD)
- `end_date` (required): End date (YYYY-MM-DD)

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "property_id": 1,
    "property_name": "Luxury Beachfront Villa",
    "start_date": "2025-06-01",
    "end_date": "2025-06-30",
    "calendar": [
      {
        "date": "2025-06-01",
        "available": true,
        "price": "250.00",
        "base_price": "250.00",
        "multiplier": "1.0",
        "currency": "USD"
      },
      {
        "date": "2025-06-02",
        "available": false,
        "price": "250.00",
        "base_price": "250.00",
        "multiplier": "1.0",
        "currency": "USD"
      },
      {
        "date": "2025-06-15",
        "available": true,
        "price": "375.00",
        "base_price": "250.00",
        "multiplier": "1.5",
        "currency": "USD"
      }
    ],
    "blocked_periods": [
      {
        "check_in": "2025-06-02",
        "check_out": "2025-06-05",
        "status": "confirmed"
      }
    ]
  }
}
```

**Frontend Use Case - Calendar Component:**

```javascript
// Fetch calendar for property
const response = await fetch(
  `/api/v1/properties/1/availability/?start_date=2025-06-01&end_date=2025-06-30`
);

const { data } = await response.json();

// Render calendar
data.calendar.forEach(day => {
  const dayElement = createDayElement(day.date);
  
  // Style based on availability
  if (!day.available) {
    dayElement.classList.add('blocked');
    dayElement.setAttribute('disabled', true);
  }
  
  // Show price
  dayElement.querySelector('.price').textContent = `$${day.price}`;
  
  // Show multiplier badge if not standard
  if (day.multiplier !== "1.0") {
    dayElement.querySelector('.badge').textContent = `${day.multiplier}x`;
  }
});
```

### 5. Calculate Total Price

```http
POST /api/v1/properties/calculate-price/
```

**Request Schema:**
```json
{
  "property_id": 1,
  "check_in": "2025-06-15",
  "check_out": "2025-06-22"
}
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "property_id": 1,
    "check_in": "2025-06-15",
    "check_out": "2025-06-22",
    "num_nights": 7,
    "base_price_per_night": "250.00",
    "currency": "USD",
    "daily_prices": [
      {
        "date": "2025-06-15",
        "base_price": "250.00",
        "multiplier": "1.5",
        "price": "375.00"
      },
      {
        "date": "2025-06-16",
        "base_price": "250.00",
        "multiplier": "1.5",
        "price": "375.00"
      },
      {
        "date": "2025-06-17",
        "base_price": "250.00",
        "multiplier": "1.0",
        "price": "250.00"
      }
    ],
    "total_price": "2125.00",
    "average_per_night": "303.57"
  }
}
```

**Frontend Use Case - Price Calculator:**

```javascript
// Calculate price when user selects dates
async function calculatePrice(propertyId, checkIn, checkOut) {
  const response = await fetch('/api/v1/properties/calculate-price/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      property_id: propertyId,
      check_in: checkIn,
      check_out: checkOut
    })
  });
  
  const { data } = await response.json();
  
  // Display total price
  document.getElementById('total-price').textContent = `$${data.total_price}`;
  document.getElementById('num-nights').textContent = `${data.num_nights} nights`;
  document.getElementById('avg-price').textContent = `$${data.average_per_night}/night`;
  
  // Show price breakdown
  data.daily_prices.forEach(day => {
    // Render daily price...
  });
}
```

---

## Bookings API

### 1. Create Booking

```http
POST /api/v1/bookings/
```

**Request Schema:**
```json
{
  "property_id": 1,
  "check_in": "2025-07-01",
  "check_out": "2025-07-07",
  "guest_name": "Jane Smith",
  "guest_email": "jane@example.com"
}
```

**Validation Rules:**
- `check_out` must be after `check_in`
- `check_in` cannot be in the past
- Maximum duration: 90 days
- `guest_name`: Only letters, spaces, and hyphens
- Property must be available for selected dates

**Response Schema:**
```json
{
  "success": true,
  "message": "Booking created successfully",
  "data": {
    "booking": {
      "id": 123,
      "property_id": 1,
      "check_in": "2025-07-01",
      "check_out": "2025-07-07",
      "num_nights": 6,
      "guest_name": "Jane Smith",
      "guest_email": "jane@example.com",
      "total_price": "1650.00",
      "status": "pending",
      "created_at": "2025-11-18T10:30:00Z"
    },
    "pricing_breakdown": {
      "num_nights": 6,
      "base_price_per_night": "250.00",
      "daily_prices": [ /* array */ ],
      "total_price": "1650.00"
    }
  }
}
```

**Error Response (Property Not Available):**
```json
{
  "success": false,
  "error": {
    "code": "CONFLICT",
    "message": "Property is not available for the selected dates",
    "details": {
      "property_id": 1,
      "check_in": "2025-07-01",
      "check_out": "2025-07-07"
    }
  }
}
```

**Frontend Use Case:**

```javascript
async function createBooking(bookingData) {
  try {
    const response = await fetch('/api/v1/bookings/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${accessToken}` // if required
      },
      body: JSON.stringify(bookingData)
    });
    
    const result = await response.json();
    
    if (result.success) {
      // Show confirmation
      showBookingConfirmation(result.data.booking);
    } else {
      // Handle error
      if (result.error.code === 'CONFLICT') {
        showMessage('Property is not available for these dates');
      }
    }
  } catch (error) {
    console.error('Booking failed:', error);
  }
}
```

### 2. List Bookings

```http
GET /api/v1/bookings/
```

**Query Parameters:**
- `property_id` (optional): Filter by property
- `status` (optional): pending, confirmed, cancelled, completed
- `guest_email` (optional): Filter by guest email
- `page` (optional): Page number
- `page_size` (optional): Items per page

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "bookings": [
      {
        "id": 123,
        "property": {
          "id": 1,
          "name": "Luxury Villa",
          "city": "Miami",
          "country": "USA"
        },
        "check_in": "2025-07-01",
        "check_out": "2025-07-07",
        "num_nights": 6,
        "guest_name": "Jane Smith",
        "guest_email": "jane@example.com",
        "total_price": "1650.00",
        "status": "confirmed",
        "created_at": "2025-11-18T10:30:00Z"
      }
    ],
    "pagination": { /* pagination object */ }
  }
}
```

### 3. Get Booking Details

```http
GET /api/v1/bookings/{id}/
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "id": 123,
    "property": {
      "id": 1,
      "name": "Luxury Villa",
      "address": "123 Ocean Drive",
      "city": "Miami",
      "country": "USA",
      "property_type": "villa"
    },
    "check_in": "2025-07-01",
    "check_out": "2025-07-07",
    "num_nights": 6,
    "guest_name": "Jane Smith",
    "guest_email": "jane@example.com",
    "total_price": "1650.00",
    "status": "confirmed",
    "created_at": "2025-11-18T10:30:00Z"
  }
}
```

### 4. Cancel Booking

```http
POST /api/v1/bookings/{id}/cancel/
```

**No Request Body Required**

**Response Schema:**
```json
{
  "success": true,
  "message": "Booking cancelled successfully",
  "data": {
    "id": 123,
    "status": "cancelled",
    /* other booking fields */
  }
}
```

### 5. Update Booking

```http
PATCH /api/v1/bookings/{id}/
```

**Request Schema (All Fields Optional):**
```json
{
  "check_in": "2025-07-02",
  "check_out": "2025-07-08",
  "guest_name": "Jane Smith-Doe"
}
```

**Note:** If dates are changed, availability is re-checked and price is recalculated.

---

## Users API

### 1. Get Current User Profile

```http
GET /api/v1/users/{id}/
```

**Headers Required:**
```
Authorization: Bearer {access_token}
```

**Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "created_at": "2025-11-18T10:00:00Z",
    "updated_at": "2025-11-18T10:00:00Z"
  }
}
```

### 2. Update User Profile

```http
PATCH /api/v1/users/{id}/
```

**Request Schema (All Fields Optional):**
```json
{
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "newemail@example.com"
}
```

---

## Error Handling

### HTTP Status Codes

| Code | Meaning | When It Occurs |
|------|---------|----------------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST (resource created) |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Invalid request format |
| 401 | Unauthorized | Missing or invalid auth token |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Resource conflict (e.g., property not available) |
| 422 | Unprocessable Entity | Validation failed |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |

### Error Response Structure

All errors follow this format:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      /* Specific error details */
    }
  }
}
```

### Common Errors

**Validation Error:**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "email": "Invalid email format",
      "password": "Password must be at least 8 characters"
    }
  }
}
```

**Not Found:**
```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Property with ID 999 not found",
    "details": {}
  }
}
```

**Unauthorized:**
```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid or expired token",
    "details": {}
  }
}
```

**Property Not Available:**
```json
{
  "success": false,
  "error": {
    "code": "CONFLICT",
    "message": "Property is not available for the selected dates",
    "details": {
      "property_id": 1,
      "check_in": "2025-07-01",
      "check_out": "2025-07-07"
    }
  }
}
```

### Frontend Error Handling

```javascript
async function apiRequest(url, options = {}) {
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      }
    });
    
    const data = await response.json();
    
    if (!data.success) {
      // Handle API error
      switch (data.error.code) {
        case 'UNAUTHORIZED':
          // Redirect to login
          redirectToLogin();
          break;
        case 'VALIDATION_ERROR':
          // Show validation errors
          displayValidationErrors(data.error.details);
          break;
        case 'NOT_FOUND':
          // Show 404 message
          show404();
          break;
        case 'CONFLICT':
          // Show conflict message
          showConflictMessage(data.error.message);
          break;
        default:
          // Generic error
          showError(data.error.message);
      }
      throw new Error(data.error.message);
    }
    
    return data.data;
  } catch (error) {
    console.error('API request failed:', error);
    throw error;
  }
}
```

---

## Frontend Integration Examples

### React Example - Property Listing

```jsx
import { useState, useEffect } from 'react';

function PropertyList() {
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    city: '',
    propertyType: '',
    minPrice: '',
    maxPrice: '',
    amenities: []
  });
  
  useEffect(() => {
    fetchProperties();
  }, [filters]);
  
  async function fetchProperties() {
    setLoading(true);
    
    // Build query string
    const params = new URLSearchParams();
    if (filters.city) params.append('city', filters.city);
    if (filters.propertyType) params.append('property_type', filters.propertyType);
    if (filters.minPrice) params.append('min_price', filters.minPrice);
    if (filters.maxPrice) params.append('max_price', filters.maxPrice);
    if (filters.amenities.length) params.append('amenities', filters.amenities.join(','));
    
    try {
      const response = await fetch(`/api/v1/properties/?${params}`);
      const data = await response.json();
      
      if (data.success) {
        setProperties(data.data.properties);
      }
    } catch (error) {
      console.error('Failed to fetch properties:', error);
    } finally {
      setLoading(false);
    }
  }
  
  return (
    <div>
      <PropertyFilters filters={filters} onChange={setFilters} />
      
      {loading ? (
        <div>Loading...</div>
      ) : (
        <div className="property-grid">
          {properties.map(property => (
            <PropertyCard key={property.id} property={property} />
          ))}
        </div>
      )}
    </div>
  );
}

function PropertyCard({ property }) {
  return (
    <div className="property-card">
      <img src={property.primary_image?.image_url} alt={property.name} />
      <h3>{property.name}</h3>
      <p>{property.city}, {property.country}</p>
      <div className="amenities">
        {property.amenities.map(amenity => (
          <span key={amenity} className="badge">{amenity}</span>
        ))}
      </div>
      <div className="price">
        ${property.base_price_per_night} / night
      </div>
      {property.distance_km && (
        <div className="distance">{property.distance_km} km away</div>
      )}
    </div>
  );
}
```

### React Example - Booking Flow

```jsx
import { useState } from 'react';

function BookingFlow({ propertyId }) {
  const [step, setStep] = useState(1); // 1: dates, 2: details, 3: confirm
  const [booking, setBooking] = useState({
    propertyId,
    checkIn: '',
    checkOut: '',
    guestName: '',
    guestEmail: ''
  });
  const [pricing, setPricing] = useState(null);
  const [loading, setLoading] = useState(false);
  
  async function handleDateSelection() {
    setLoading(true);
    
    try {
      // Calculate price
      const response = await fetch('/api/v1/properties/calculate-price/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          property_id: booking.propertyId,
          check_in: booking.checkIn,
          check_out: booking.checkOut
        })
      });
      
      const data = await response.json();
      
      if (data.success) {
        setPricing(data.data);
        setStep(2);
      }
    } catch (error) {
      alert('Failed to calculate price');
    } finally {
      setLoading(false);
    }
  }
  
  async function handleSubmit() {
    setLoading(true);
    
    try {
      const response = await fetch('/api/v1/bookings/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          property_id: booking.propertyId,
          check_in: booking.checkIn,
          check_out: booking.checkOut,
          guest_name: booking.guestName,
          guest_email: booking.guestEmail
        })
      });
      
      const data = await response.json();
      
      if (data.success) {
        setStep(3);
        // Show confirmation
      } else if (data.error.code === 'CONFLICT') {
        alert('Property is not available for selected dates');
      }
    } catch (error) {
      alert('Booking failed');
    } finally {
      setLoading(false);
    }
  }
  
  return (
    <div>
      {step === 1 && (
        <DateSelection
          checkIn={booking.checkIn}
          checkOut={booking.checkOut}
          onChange={(dates) => setBooking({ ...booking, ...dates })}
          onNext={handleDateSelection}
        />
      )}
      
      {step === 2 && (
        <GuestDetails
          guestName={booking.guestName}
          guestEmail={booking.guestEmail}
          pricing={pricing}
          onChange={(details) => setBooking({ ...booking, ...details })}
          onSubmit={handleSubmit}
        />
      )}
      
      {step === 3 && (
        <BookingConfirmation booking={booking} />
      )}
    </div>
  );
}
```

### Vue.js Example - Calendar Component

```vue
<template>
  <div class="calendar">
    <div v-for="day in calendar" :key="day.date" 
         :class="['day', { blocked: !day.available }]">
      <div class="date">{{ formatDate(day.date) }}</div>
      <div class="price">${{ day.price }}</div>
      <span v-if="day.multiplier !== '1.0'" class="badge">
        {{ day.multiplier }}x
      </span>
    </div>
  </div>
</template>

<script>
export default {
  props: ['propertyId'],
  data() {
    return {
      calendar: [],
      startDate: new Date(),
      endDate: null
    };
  },
  mounted() {
    this.fetchCalendar();
  },
  methods: {
    async fetchCalendar() {
      const start = this.formatDateISO(this.startDate);
      const end = this.formatDateISO(this.getEndDate());
      
      const response = await fetch(
        `/api/v1/properties/${this.propertyId}/availability/?start_date=${start}&end_date=${end}`
      );
      
      const data = await response.json();
      
      if (data.success) {
        this.calendar = data.data.calendar;
      }
    },
    formatDate(dateStr) {
      return new Date(dateStr).toLocaleDateString();
    },
    formatDateISO(date) {
      return date.toISOString().split('T')[0];
    },
    getEndDate() {
      const end = new Date(this.startDate);
      end.setMonth(end.getMonth() + 1);
      return end;
    }
  }
};
</script>
```

---

## TypeScript Interfaces

```typescript
// User Types
interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

interface LoginResponse {
  user: User;
  access_token: string;
  refresh_token: string;
}

// Property Types
interface Property {
  id: number;
  name: string;
  description: string | null;
  property_type: 'apartment' | 'house' | 'villa' | 'condo' | 'studio' | 'other';
  address: string;
  city: string;
  country: string;
  latitude: number;
  longitude: number;
  bedrooms: number;
  bathrooms: number;
  max_guests: number;
  base_price_per_night: string;
  currency: string;
  created_at: string;
  updated_at: string;
  images: PropertyImage[];
  primary_image: PropertyImage | null;
  amenities: string[];
  distance_km?: number;
  pricing?: PricingInfo;
}

interface PropertyImage {
  id: number;
  image_url: string;
  is_primary: boolean;
}

interface PricingInfo {
  property_id: number;
  check_in: string;
  check_out: string;
  num_nights: number;
  total_price: string;
  average_per_night: string;
}

interface DailyPrice {
  date: string;
  base_price: string;
  multiplier: string;
  price: string;
}

interface CalendarDay {
  date: string;
  available: boolean;
  price: string;
  base_price: string;
  multiplier: string;
  currency: string;
}

// Booking Types
interface Booking {
  id: number;
  property_id: number;
  check_in: string;
  check_out: string;
  num_nights: number;
  guest_name: string;
  guest_email: string;
  total_price: string;
  status: 'pending' | 'confirmed' | 'cancelled' | 'completed';
  created_at: string;
}

interface BookingWithProperty extends Booking {
  property: {
    id: number;
    name: string;
    city: string;
    country: string;
  };
}

// API Response Types
interface APIResponse<T> {
  success: boolean;
  message: string;
  data: T;
}

interface APIError {
  success: false;
  error: {
    code: string;
    message: string;
    details: Record<string, any>;
  };
}

interface PaginatedResponse<T> {
  items: T[];
  pagination: {
    page: number;
    page_size: number;
    total_pages: number;
    total_items: number;
    has_next: boolean;
    has_previous: boolean;
  };
}

// Filter Types
interface PropertyFilters {
  property_type?: string;
  city?: string;
  country?: string;
  min_price?: number;
  max_price?: number;
  bedrooms?: number;
  min_bedrooms?: number;
  bathrooms?: number;
  min_bathrooms?: number;
  max_guests?: number;
  amenities?: string[];
  latitude?: number;
  longitude?: number;
  radius_km?: number;
  check_in?: string;
  check_out?: string;
  page?: number;
  page_size?: number;
}
```

---

## Rate Limiting

- **Anonymous Users:** 100 requests/hour
- **Authenticated Users:** 1000 requests/hour
- **Login Endpoint:** 5 attempts/minute

**Rate Limit Headers:**
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 995
```

---

## Best Practices

1. **Always handle errors gracefully**
2. **Store tokens securely** (httpOnly cookies or secure storage)
3. **Refresh tokens before they expire**
4. **Show loading states during API calls**
5. **Validate user input on frontend** (in addition to backend validation)
6. **Use debouncing for search/filter inputs**
7. **Cache property data when appropriate**
8. **Handle offline scenarios**
9. **Show meaningful error messages to users**
10. **Test with different network conditions**

---

## Testing the API

**Interactive Documentation:**
- Swagger UI: http://localhost:8000/api/docs/
- Try out all endpoints directly in the browser

**Example cURL Commands:**

```bash
# List properties
curl http://localhost:8000/api/v1/properties/

# Search with filters
curl "http://localhost:8000/api/v1/properties/?city=Miami&min_bedrooms=2"

# Get availability
curl "http://localhost:8000/api/v1/properties/1/availability/?start_date=2025-06-01&end_date=2025-06-30"

# Create booking
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Content-Type: application/json" \
  -d '{"property_id":1,"check_in":"2025-07-01","check_out":"2025-07-07","guest_name":"John Doe","guest_email":"john@example.com"}'
```

---

## Support

For detailed API documentation, see:
- `API_DOCUMENTATION.md` - Complete API reference
- `FEATURES_IMPLEMENTED.md` - All features explained
- `DATABASE_SCHEMAS.txt` - Database structure

**Questions?** Refer to the interactive Swagger documentation at http://localhost:8000/api/docs/

---

**Happy Coding! 🚀**

