from django.contrib import admin
from apps.core.models import (
    User,
    Property,
    PropertyAmenity,
    PropertyImage,
    PricingRule,
    Booking
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'first_name', 'last_name', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-created_at',)


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'property_type', 'city', 'country', 'base_price_per_night', 'currency', 'created_at')
    list_filter = ('property_type', 'city', 'country', 'currency')
    search_fields = ('name', 'city', 'country', 'address')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PropertyAmenity)
class PropertyAmenityAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'amenity')
    list_filter = ('amenity',)
    search_fields = ('property__name', 'amenity')


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'image_url', 'is_primary')
    list_filter = ('is_primary',)
    search_fields = ('property__name',)


@admin.register(PricingRule)
class PricingRuleAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'start_date', 'end_date', 'price_multiplier')
    list_filter = ('start_date', 'end_date')
    search_fields = ('property__name',)
    ordering = ('-start_date',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'guest_name', 'guest_email', 'check_in', 'check_out', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'check_in', 'check_out')
    search_fields = ('property__name', 'guest_name', 'guest_email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

