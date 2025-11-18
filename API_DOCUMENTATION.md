# API Documentation - Property Rental Platform

Complete API reference for the Django REST Framework property rental system.

## Base URL

```
http://localhost:8000/api/v1/
```

## Interactive Documentation

- **Swagger UI:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **OpenAPI Schema:** http://localhost:8000/api/schema/

---

## Table of Contents

1. [Authentication](#authentication)
2. [Users](#users)
3. [Properties](#properties)
4. [Property Search & Filtering](#property-search--filtering)
5. [Calendar & Availability](#calendar--availability)
6. [Dynamic Pricing](#dynamic-pricing)
7. [Geolocation Search](#geolocation-search)
8. [Bookings](#bookings)

---

## Authentication

### Login
```http
POST /api/v1/auth/login/
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe"
    },
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### Refresh Token
```http
POST /api/v1/auth/refresh/
```

**Request Body:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

## Properties

### List All Properties

```http
GET /api/v1/properties/
```

**Query Parameters** (all optional):

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `property_type` | string | Filter by type: apartment, house, villa, condo, studio | `?property_type=apartment` |
| `city` | string | Filter by city | `?city=Miami` |
| `country` | string | Filter by country | `?country=USA` |
| `min_price` | decimal | Minimum price per night | `?min_price=100` |
| `max_price` | decimal | Maximum price per night | `?max_price=500` |
| `bedrooms` | integer | Exact number of bedrooms | `?bedrooms=2` |
| `min_bedrooms` | integer | Minimum bedrooms | `?min_bedrooms=2` |
| `bathrooms` | float | Minimum bathrooms | `?bathrooms=1.5` |
| `min_bathrooms` | float | Minimum bathrooms | `?min_bathrooms=1` |
| `max_guests` | integer | Minimum guest capacity | `?max_guests=4` |
| `amenities` | string | Comma-separated amenities | `?amenities=WiFi,Pool,Parking` |
| `check_in` | date | Check-in date (YYYY-MM-DD) | `?check_in=2025-06-01` |
| `check_out` | date | Check-out date (YYYY-MM-DD) | `?check_out=2025-06-07` |
| `page` | integer | Page number | `?page=1` |
| `page_size` | integer | Items per page (max 100) | `?page_size=20` |

**Example Request:**
```http
GET /api/v1/properties/?city=Miami&min_bedrooms=2&amenities=WiFi,Pool&check_in=2025-06-01&check_out=2025-06-07
```

**Response:**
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
        "images": [
          {
            "id": 1,
            "image_url": "https://example.com/image1.jpg",
            "is_primary": true
          }
        ],
        "primary_image": {
          "id": 1,
          "image_url": "https://example.com/image1.jpg",
          "is_primary": true
        },
        "amenities": ["WiFi", "Pool", "Air Conditioning", "Kitchen"],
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

### Get Property Details

```http
GET /api/v1/properties/{id}/
```

**Response includes:**
- Complete property information
- All images (with primary image designation)
- All amenities
- Pricing rules

**Example:**
```http
GET /api/v1/properties/1/
```

### Create Property

```http
POST /api/v1/properties/
```

**Request Body:**
```json
{
  "name": "Cozy Downtown Apartment",
  "description": "Modern apartment in the heart of the city",
  "property_type": "apartment",
  "address": "456 Main Street",
  "city": "New York",
  "country": "USA",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "bedrooms": 2,
  "bathrooms": 1,
  "max_guests": 4,
  "base_price_per_night": 150.00,
  "currency": "USD"
}
```

### Update Property

```http
PUT /api/v1/properties/{id}/
PATCH /api/v1/properties/{id}/
```

**Request Body:** (same as create, all fields optional for PATCH)

### Delete Property

```http
DELETE /api/v1/properties/{id}/
```

---

## Property Search & Filtering

### Advanced Filtering Example

```http
GET /api/v1/properties/?property_type=villa&city=Miami&min_price=200&max_price=500&min_bedrooms=3&amenities=WiFi,Pool,Kitchen&check_in=2025-07-01&check_out=2025-07-15
```

**This query finds:**
- Villas in Miami
- Price between $200-$500 per night
- At least 3 bedrooms
- With WiFi, Pool, and Kitchen
- Available from July 1-15, 2025

---

## Calendar & Availability

### Get Property Availability Calendar

```http
GET /api/v1/properties/{id}/availability/?start_date=2025-06-01&end_date=2025-06-30
```

**Query Parameters:**
- `start_date` (required): Start date (YYYY-MM-DD)
- `end_date` (required): End date (YYYY-MM-DD)

**Response:**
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

**Features:**
- ✅ Shows available and blocked dates
- ✅ Dynamic pricing per day
- ✅ Price multipliers (seasonal pricing)
- ✅ Existing bookings

---

## Dynamic Pricing

### Calculate Total Price for Date Range

```http
POST /api/v1/properties/calculate-price/
```

**Request Body:**
```json
{
  "property_id": 1,
  "check_in": "2025-06-15",
  "check_out": "2025-06-22"
}
```

**Response:**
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

**Features:**
- ✅ Day-by-day price breakdown
- ✅ Applies pricing rules (seasonal pricing)
- ✅ Shows multipliers
- ✅ Calculates total cost

---

## Geolocation Search

### Search Properties by Location

```http
GET /api/v1/properties/search-by-location/
```

**Query Parameters:**
- `latitude` (required): Latitude coordinate
- `longitude` (required): Longitude coordinate
- `radius_km` (optional): Search radius in kilometers (default: 10, max: 100)
- `page` (optional): Page number
- `page_size` (optional): Items per page

**Example:**
```http
GET /api/v1/properties/search-by-location/?latitude=25.7617&longitude=-80.1918&radius_km=5
```

**Response:**
```json
{
  "success": true,
  "message": "Success",
  "data": {
    "properties": [
      {
        "id": 1,
        "name": "Beachfront Condo",
        "city": "Miami",
        "country": "USA",
        "latitude": 25.7650,
        "longitude": -80.1936,
        "distance_km": 0.42,
        ...
      },
      {
        "id": 5,
        "name": "Downtown Apartment",
        "city": "Miami",
        "country": "USA",
        "latitude": 25.7743,
        "longitude": -80.1937,
        "distance_km": 1.58,
        ...
      }
    ],
    "search_center": {
      "latitude": 25.7617,
      "longitude": -80.1918,
      "radius_km": 5
    },
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total_pages": 1,
      "total_items": 12,
      "has_next": false,
      "has_previous": false
    }
  }
}
```

**Features:**
- ✅ Finds properties within radius
- ✅ Calculates distance using Haversine formula
- ✅ Returns results sorted by distance
- ✅ Perfect for map-based search

**Use Cases:**
- Show properties on a map
- "Find properties near me"
- "Properties within 10km of downtown"
- Filter by distance from point of interest

---

## Bookings

### List All Bookings

```http
GET /api/v1/bookings/
```

**Query Parameters:**
- `property_id`: Filter by property
- `status`: Filter by status (pending, confirmed, cancelled, completed)
- `guest_email`: Filter by guest email
- `page`: Page number
- `page_size`: Items per page

**Example:**
```http
GET /api/v1/bookings/?property_id=1&status=confirmed
```

### Create Booking

```http
POST /api/v1/bookings/
```

**Request Body:**
```json
{
  "property_id": 1,
  "check_in": "2025-07-01",
  "check_out": "2025-07-07",
  "guest_name": "Jane Smith",
  "guest_email": "jane@example.com"
}
```

**Response:**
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
      "daily_prices": [...],
      "total_price": "1650.00"
    }
  }
}
```

**Features:**
- ✅ Validates property availability
- ✅ Automatically calculates total price with dynamic pricing
- ✅ Creates booking with pending status
- ✅ Returns pricing breakdown

### Get Booking Details

```http
GET /api/v1/bookings/{id}/
```

### Update Booking

```http
PUT /api/v1/bookings/{id}/
PATCH /api/v1/bookings/{id}/
```

**Request Body:**
```json
{
  "check_in": "2025-07-02",
  "check_out": "2025-07-08",
  "guest_name": "Jane Smith-Doe"
}
```

**Features:**
- ✅ Validates new dates for availability
- ✅ Recalculates price if dates change
- ✅ Cannot modify cancelled/completed bookings

### Cancel Booking

```http
POST /api/v1/bookings/{id}/cancel/
```

**Response:**
```json
{
  "success": true,
  "message": "Booking cancelled successfully",
  "data": {
    "id": 123,
    "status": "cancelled",
    ...
  }
}
```

### Confirm Booking (Admin/Manager)

```http
POST /api/v1/bookings/{id}/confirm/
```

Changes status from `pending` to `confirmed`.

### Complete Booking (Admin/Manager)

```http
POST /api/v1/bookings/{id}/complete/
```

Marks booking as `completed` after check-out date.

### Delete Booking

```http
DELETE /api/v1/bookings/{id}/
```

---

## Complete API Endpoint Reference

### Authentication
- `POST /api/v1/auth/login/` - Login
- `POST /api/v1/auth/refresh/` - Refresh token

### Users
- `GET /api/v1/users/` - List users
- `POST /api/v1/users/` - Create user
- `GET /api/v1/users/{id}/` - Get user
- `PUT /api/v1/users/{id}/` - Update user
- `PATCH /api/v1/users/{id}/` - Partial update
- `DELETE /api/v1/users/{id}/` - Delete user

### Properties
- `GET /api/v1/properties/` - List properties (with advanced filters)
- `POST /api/v1/properties/` - Create property
- `GET /api/v1/properties/{id}/` - Get property details
- `PUT /api/v1/properties/{id}/` - Update property
- `PATCH /api/v1/properties/{id}/` - Partial update
- `DELETE /api/v1/properties/{id}/` - Delete property

### Property Special Features
- `GET /api/v1/properties/{id}/availability/` - Get availability calendar
- `POST /api/v1/properties/calculate-price/` - Calculate dynamic pricing
- `GET /api/v1/properties/search-by-location/` - Geolocation search

### Bookings
- `GET /api/v1/bookings/` - List bookings
- `POST /api/v1/bookings/` - Create booking
- `GET /api/v1/bookings/{id}/` - Get booking
- `PUT /api/v1/bookings/{id}/` - Update booking
- `PATCH /api/v1/bookings/{id}/` - Partial update
- `DELETE /api/v1/bookings/{id}/` - Delete booking
- `POST /api/v1/bookings/{id}/cancel/` - Cancel booking
- `POST /api/v1/bookings/{id}/confirm/` - Confirm booking
- `POST /api/v1/bookings/{id}/complete/` - Complete booking

---

## Error Responses

All errors follow a consistent format:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "check_out": "check_out must be after check_in"
    }
  }
}
```

**Error Codes:**
- `BAD_REQUEST` (400)
- `UNAUTHORIZED` (401)
- `FORBIDDEN` (403)
- `NOT_FOUND` (404)
- `CONFLICT` (409) - Property not available
- `VALIDATION_ERROR` (422)
- `TOO_MANY_REQUESTS` (429)
- `INTERNAL_SERVER_ERROR` (500)

---

## Testing with cURL

### List properties with filters
```bash
curl "http://localhost:8000/api/v1/properties/?city=Miami&min_bedrooms=2"
```

### Create booking
```bash
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": 1,
    "check_in": "2025-07-01",
    "check_out": "2025-07-07",
    "guest_name": "John Doe",
    "guest_email": "john@example.com"
  }'
```

### Search by location
```bash
curl "http://localhost:8000/api/v1/properties/search-by-location/?latitude=25.7617&longitude=-80.1918&radius_km=10"
```

### Get availability calendar
```bash
curl "http://localhost:8000/api/v1/properties/1/availability/?start_date=2025-06-01&end_date=2025-06-30"
```

---

## Pagination

All list endpoints support pagination:

```json
{
  "properties": [...],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "total_items": 94,
    "has_next": true,
    "has_previous": false
  }
}
```

**Navigate pages:**
- Next page: `?page=2`
- Larger page size: `?page_size=50` (max 100)

---

## Rate Limiting

- Anonymous: 100 requests/hour
- Authenticated: 1000 requests/hour
- Login endpoint: 5 attempts/minute

**Headers:**
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 995
```

---

## Best Practices

1. **Always validate dates** before booking
2. **Check availability** using the availability endpoint
3. **Calculate price** before showing to users
4. **Use pagination** for large result sets
5. **Filter by amenities** to improve user experience
6. **Implement map search** using geolocation endpoint
7. **Show calendar view** for better UX

---

For more details, visit the interactive documentation at:
- http://localhost:8000/api/docs/

