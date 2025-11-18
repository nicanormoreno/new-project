#!/usr/bin/env python
"""
Test script for map bounds auto-correction feature.
Run this after starting the Django server to verify the auto-correction works.
"""

import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000/api/v1/properties/map-view/"

def print_test_result(test_name: str, response: requests.Response, expected_success: bool = True):
    """Print formatted test result."""
    print(f"\n{'='*80}")
    print(f"TEST: {test_name}")
    print(f"{'='*80}")
    print(f"Status Code: {response.status_code}")
    
    try:
        data = response.json()
        print(f"Success: {data.get('success', 'N/A')}")
        print(f"Message: {data.get('message', 'N/A')}")
        
        if data.get('success'):
            result_data = data.get('data', {})
            print(f"Total Properties: {result_data.get('total_properties', 0)}")
            print(f"Zoom Level: {result_data.get('zoom_level', 'N/A')}")
            print(f"Bounds Applied: {result_data.get('bounds_applied', False)}")
            print(f"Clusters: {len(result_data.get('clusters', []))}")
            print(f"Markers: {len(result_data.get('markers', []))}")
        else:
            print(f"Error Details: {json.dumps(data.get('data', {}), indent=2)}")
        
        # Verify expectation
        if (data.get('success') == expected_success):
            print("✅ PASSED")
        else:
            print("❌ FAILED - Unexpected result")
            
    except json.JSONDecodeError:
        print("❌ ERROR: Invalid JSON response")
        print(response.text)

def test_latitude_out_of_range():
    """Test latitude values outside -90 to 90 range."""
    params = {
        'zoom': 10,
        'north': 95,  # Should be corrected to 90
        'south': 25,
        'east': -80,
        'west': -81
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Latitude Out of Range (north=95)", response, expected_success=True)

def test_longitude_out_of_range():
    """Test longitude values outside -180 to 180 range."""
    params = {
        'zoom': 10,
        'north': 30,
        'south': 20,
        'east': 200,  # Should be corrected to 180
        'west': -190  # Should be corrected to -180
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Longitude Out of Range (east=200, west=-190)", response, expected_success=True)

def test_inverted_bounds():
    """Test bounds where north < south."""
    params = {
        'zoom': 10,
        'north': 20,  # Should be swapped with south
        'south': 30,  # Should be swapped with north
        'east': -80,
        'west': -90
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Inverted Bounds (north=20, south=30)", response, expected_success=True)

def test_equal_bounds():
    """Test bounds where north = south."""
    params = {
        'zoom': 10,
        'north': 25,  # Should get buffer
        'south': 25,  # Should get buffer
        'east': -80,
        'west': -81
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Equal Bounds (north=south=25)", response, expected_success=True)

def test_valid_bounds():
    """Test with valid bounds."""
    params = {
        'zoom': 12,
        'north': 25.8,
        'south': 25.7,
        'east': -80.1,
        'west': -80.2
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Valid Bounds", response, expected_success=True)

def test_no_bounds():
    """Test without bounds (should work)."""
    params = {'zoom': 10}
    response = requests.get(BASE_URL, params=params)
    print_test_result("No Bounds (only zoom)", response, expected_success=True)

def test_incomplete_bounds():
    """Test with incomplete bounds (should fail)."""
    params = {
        'zoom': 10,
        'north': 30,
        'south': 20
        # Missing east and west - should error
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Incomplete Bounds (missing east/west)", response, expected_success=False)

def test_non_numeric_bounds():
    """Test with non-numeric bounds (should fail)."""
    params = {
        'zoom': 10,
        'north': 'abc',
        'south': 25,
        'east': -80,
        'west': -81
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Non-Numeric Bounds (north='abc')", response, expected_success=False)

def test_multiple_corrections():
    """Test multiple corrections at once."""
    params = {
        'zoom': 10,
        'north': 100,  # Should be corrected to 90
        'south': -95,  # Should be corrected to -90
        'east': 200,   # Should be corrected to 180
        'west': -200   # Should be corrected to -180
    }
    response = requests.get(BASE_URL, params=params)
    print_test_result("Multiple Corrections", response, expected_success=True)

def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("MAP BOUNDS AUTO-CORRECTION TEST SUITE")
    print("="*80)
    print("\nMake sure the Django server is running on http://localhost:8000")
    print("Press Enter to continue or Ctrl+C to cancel...")
    input()
    
    try:
        # Test auto-correction cases (should succeed)
        test_valid_bounds()
        test_no_bounds()
        test_latitude_out_of_range()
        test_longitude_out_of_range()
        test_inverted_bounds()
        test_equal_bounds()
        test_multiple_corrections()
        
        # Test error cases (should fail gracefully)
        test_incomplete_bounds()
        test_non_numeric_bounds()
        
        print("\n" + "="*80)
        print("ALL TESTS COMPLETED")
        print("="*80)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server.")
        print("Make sure Django is running: python manage.py runserver")
    except KeyboardInterrupt:
        print("\n\nTests cancelled by user.")

if __name__ == "__main__":
    main()

