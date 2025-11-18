#!/usr/bin/env python
"""
Script to migrate data from SQLite (sample-data.db) to PostgreSQL.
Run this after setting up Django models and running migrations.

Usage:
    python migrate_sqlite_to_postgres.py
"""
import os
import sys
import sqlite3
import django
from decimal import Decimal

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.core.models import Property, PropertyAmenity, PropertyImage, PricingRule, Booking


def migrate_data():
    """Migrate all data from SQLite to PostgreSQL via Django ORM."""
    
    # Connect to SQLite database
    sqlite_conn = sqlite3.connect('sample-data.db')
    sqlite_cursor = sqlite_conn.cursor()
    
    print("🔄 Starting migration from SQLite to PostgreSQL...")
    print("-" * 60)
    
    # Clear existing data (optional - be careful in production!)
    print("\n📋 Clearing existing data...")
    Booking.objects.all().delete()
    PricingRule.objects.all().delete()
    PropertyImage.objects.all().delete()
    PropertyAmenity.objects.all().delete()
    Property.objects.all().delete()
    print("✅ Existing data cleared")
    
    # Migrate Properties
    print("\n🏠 Migrating properties...")
    sqlite_cursor.execute("SELECT * FROM properties")
    properties = sqlite_cursor.fetchall()
    
    property_map = {}  # Map old IDs to new objects
    
    for row in properties:
        property_obj = Property.objects.create(
            name=row[1],
            description=row[2],
            property_type=row[3],
            address=row[4],
            city=row[5],
            country=row[6],
            latitude=row[7],
            longitude=row[8],
            bedrooms=row[9],
            bathrooms=row[10],
            max_guests=row[11],
            base_price_per_night=Decimal(str(row[12])),
            currency=row[13] or 'USD',
        )
        property_map[row[0]] = property_obj
        print(f"  ✓ Migrated: {property_obj.name}")
    
    print(f"✅ Migrated {len(properties)} properties")
    
    # Migrate Property Amenities
    print("\n🎯 Migrating property amenities...")
    sqlite_cursor.execute("SELECT * FROM property_amenities")
    amenities = sqlite_cursor.fetchall()
    
    for row in amenities:
        old_property_id = row[1]
        if old_property_id in property_map:
            PropertyAmenity.objects.create(
                property=property_map[old_property_id],
                amenity=row[2]
            )
    
    print(f"✅ Migrated {len(amenities)} amenities")
    
    # Migrate Property Images
    print("\n📸 Migrating property images...")
    sqlite_cursor.execute("SELECT * FROM property_images")
    images = sqlite_cursor.fetchall()
    
    for row in images:
        old_property_id = row[1]
        if old_property_id in property_map:
            PropertyImage.objects.create(
                property=property_map[old_property_id],
                image_url=row[2],
                is_primary=bool(row[3])
            )
    
    print(f"✅ Migrated {len(images)} images")
    
    # Migrate Pricing Rules
    print("\n💰 Migrating pricing rules...")
    sqlite_cursor.execute("SELECT * FROM pricing_rules")
    pricing_rules = sqlite_cursor.fetchall()
    
    for row in pricing_rules:
        old_property_id = row[1]
        if old_property_id in property_map:
            PricingRule.objects.create(
                property=property_map[old_property_id],
                start_date=row[2],
                end_date=row[3],
                price_multiplier=Decimal(str(row[4])) if row[4] else Decimal('1.0')
            )
    
    print(f"✅ Migrated {len(pricing_rules)} pricing rules")
    
    # Migrate Bookings
    print("\n📅 Migrating bookings...")
    sqlite_cursor.execute("SELECT * FROM bookings")
    bookings = sqlite_cursor.fetchall()
    
    for row in bookings:
        old_property_id = row[1]
        if old_property_id in property_map:
            Booking.objects.create(
                property=property_map[old_property_id],
                check_in=row[2],
                check_out=row[3],
                guest_name=row[4],
                guest_email=row[5],
                total_price=Decimal(str(row[6])) if row[6] else None,
                status=row[7] or 'confirmed'
            )
    
    print(f"✅ Migrated {len(bookings)} bookings")
    
    # Close SQLite connection
    sqlite_conn.close()
    
    print("\n" + "=" * 60)
    print("🎉 Migration completed successfully!")
    print("=" * 60)
    
    # Print summary
    print("\n📊 Summary:")
    print(f"   • Properties: {Property.objects.count()}")
    print(f"   • Amenities: {PropertyAmenity.objects.count()}")
    print(f"   • Images: {PropertyImage.objects.count()}")
    print(f"   • Pricing Rules: {PricingRule.objects.count()}")
    print(f"   • Bookings: {Booking.objects.count()}")


if __name__ == '__main__':
    try:
        migrate_data()
    except Exception as e:
        print(f"\n❌ Error during migration: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

