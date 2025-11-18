# Testing Guide - Django REST API

## ✅ Server is Running!

The Django development server should now be running at:
- **API Base:** http://localhost:8000/api/v1/
- **Swagger Docs:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **Admin Panel:** http://localhost:8000/admin/

---

## 🧪 Quick Tests

### 1. Test API Health (Browser or cURL)

```bash
# Open in browser:
http://localhost:8000/api/v1/properties/

# Or use cURL:
curl http://localhost:8000/api/v1/properties/
```

### 2. Test Properties List with Filters

```bash
# Get properties in Miami
curl "http://localhost:8000/api/v1/properties/?city=Miami"

# Get villas with pools
curl "http://localhost:8000/api/v1/properties/?property_type=villa&amenities=Pool"

# Get properties with 2+ bedrooms under $300/night
curl "http://localhost:8000/api/v1/properties/?min_bedrooms=2&max_price=300"
```

### 3. Test Geolocation Search

```bash
# Find properties near coordinates (Miami Beach)
curl "http://localhost:8000/api/v1/properties/search-by-location/?latitude=25.7617&longitude=-80.1918&radius_km=10"
```

### 4. Test Availability Calendar

```bash
# Get availability for June 2025
curl "http://localhost:8000/api/v1/properties/1/availability/?start_date=2025-06-01&end_date=2025-06-30"
```

### 5. Test Dynamic Pricing

```bash
# Calculate price for 7 nights
curl -X POST http://localhost:8000/api/v1/properties/calculate-price/ \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": 1,
    "check_in": "2025-07-01",
    "check_out": "2025-07-08"
  }'
```

### 6. Test Booking Creation

```bash
# Create a booking
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": 1,
    "check_in": "2025-07-15",
    "check_out": "2025-07-22",
    "guest_name": "John Doe",
    "guest_email": "john@example.com"
  }'
```

### 7. View All Bookings

```bash
curl http://localhost:8000/api/v1/bookings/
```

---

## 🌐 Interactive Testing (Swagger UI)

Visit: **http://localhost:8000/api/docs/**

The Swagger UI provides:
- ✅ Interactive API exploration
- ✅ Try out all endpoints
- ✅ See request/response examples
- ✅ View all available filters and parameters

---

## 📊 Available Data

The `sample-data.db` includes:
- **50+ Properties** (apartments, houses, villas)
- **Multiple Cities** (Miami, New York, Los Angeles, etc.)
- **Amenities** (WiFi, Pool, Parking, Kitchen, etc.)
- **Pricing Rules** (seasonal pricing)
- **Images** for each property
- **Existing Bookings**

---

## 🔍 Test All Features

### Calendar Integration ✅
```bash
GET /api/v1/properties/{id}/availability/?start_date=2025-06-01&end_date=2025-06-30
```

### Filtering System ✅
```bash
GET /api/v1/properties/?property_type=villa&city=Miami&min_bedrooms=3&amenities=Pool,WiFi
```

### Geolocation ✅
```bash
GET /api/v1/properties/search-by-location/?latitude=25.7617&longitude=-80.1918&radius_km=5
```

### Dynamic Pricing ✅
```bash
POST /api/v1/properties/calculate-price/
```

### Property Listings ✅
```bash
GET /api/v1/properties/
```

### Bookings ✅
```bash
GET  /api/v1/bookings/
POST /api/v1/bookings/
GET  /api/v1/bookings/{id}/
POST /api/v1/bookings/{id}/cancel/
```

---

##  Advanced Filter Examples

### Find luxury villas in Miami with pool
```bash
curl "http://localhost:8000/api/v1/properties/?property_type=villa&city=Miami&min_price=200&amenities=Pool"
```

### Find available properties for specific dates
```bash
curl "http://localhost:8000/api/v1/properties/?check_in=2025-07-01&check_out=2025-07-07"
```

### Find properties near downtown with 2+ bedrooms
```bash
curl "http://localhost:8000/api/v1/properties/search-by-location/?latitude=25.7617&longitude=-80.1918&radius_km=5&min_bedrooms=2"
```

---

## 🛠️ Troubleshooting

### Server not responding?
Check if it's running:
```bash
lsof -i :8000
```

### Restart server:
```bash
cd /Users/nicanormorenodipietro/Documents/new-project
source venv/bin/activate
python3 manage.py runserver --settings=config.settings_sqlite
```

### View server logs:
The server outputs logs directly to the terminal where it's running.

---

## 📚 Documentation

- **Full API Docs:** `API_DOCUMENTATION.md`
- **Features List:** `FEATURES_IMPLEMENTED.md`
- **Setup Guide:** `SETUP_INSTRUCTIONS.md`

---

## 🎉 All Features Working!

✅ Calendar integration with availability
✅ Advanced filtering (type, price, rooms, amenities, location)
✅ Geolocation search with distance calculation
✅ Dynamic pricing with seasonal adjustments
✅ Property listings with images and amenities
✅ Complete booking system
✅ RESTful API with proper HTTP methods
✅ Pydantic validation (Python's Zod)
✅ Security features (OWASP Top 10)
✅ Interactive API documentation

---

**Enjoy testing! 🚀**

Open http://localhost:8000/api/docs/ in your browser to explore all endpoints interactively!

