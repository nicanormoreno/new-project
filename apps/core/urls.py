"""
URL routing for core app.
Follows RESTful conventions.
"""
from django.urls import path
from apps.core.controllers.user_controller import UserController, UserDetailController
from apps.core.controllers.auth_controller import AuthController, TokenRefreshController
from apps.core.controllers.property_controller import (
    PropertyController,
    PropertyDetailController,
    PropertyAvailabilityController,
    PropertyPricingController,
    PropertyLocationSearchController
)
from apps.core.controllers.booking_controller import (
    BookingController,
    BookingDetailController,
    BookingCancelController,
    BookingConfirmController,
    BookingCompleteController
)
from apps.core.controllers.map_controller import MapViewController

app_name = 'core'

urlpatterns = [
    # Authentication endpoints
    path('auth/login/', AuthController.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshController.as_view(), name='token-refresh'),
    
    # User endpoints (RESTful)
    path('users/', UserController.as_view(), name='users-list'),
    path('users/<int:user_id>/', UserDetailController.as_view(), name='users-detail'),
    
    # Property endpoints (RESTful)
    path('properties/', PropertyController.as_view(), name='properties-list'),
    path('properties/<int:property_id>/', PropertyDetailController.as_view(), name='properties-detail'),
    
    # Property special endpoints
    path('properties/<int:property_id>/availability/', PropertyAvailabilityController.as_view(), name='property-availability'),
    path('properties/calculate-price/', PropertyPricingController.as_view(), name='property-calculate-price'),
    path('properties/search-by-location/', PropertyLocationSearchController.as_view(), name='property-search-location'),
    path('properties/map-view/', MapViewController.as_view(), name='property-map-view'),
    
    # Booking endpoints (RESTful)
    path('bookings/', BookingController.as_view(), name='bookings-list'),
    path('bookings/<int:booking_id>/', BookingDetailController.as_view(), name='bookings-detail'),
    
    # Booking action endpoints
    path('bookings/<int:booking_id>/cancel/', BookingCancelController.as_view(), name='booking-cancel'),
    path('bookings/<int:booking_id>/confirm/', BookingConfirmController.as_view(), name='booking-confirm'),
    path('bookings/<int:booking_id>/complete/', BookingCompleteController.as_view(), name='booking-complete'),
]

