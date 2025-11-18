"""
Geographic clustering utilities for map visualization.
Implements clustering algorithm for grouping nearby properties.
"""
import math
from typing import List, Dict, Any
from decimal import Decimal


class GeoCluster:
    """Handles geographic clustering for map markers."""
    
    # Zoom level to grid size mapping (in degrees)
    # Higher zoom = smaller grid = more markers visible
    ZOOM_GRID_SIZES = {
        1: 20.0,   # World view - very large clusters
        2: 10.0,
        3: 5.0,
        4: 3.0,
        5: 2.0,
        6: 1.0,
        7: 0.5,
        8: 0.3,
        9: 0.2,
        10: 0.1,
        11: 0.05,
        12: 0.03,
        13: 0.02,
        14: 0.01,
        15: 0.005,
        16: 0.003,
        17: 0.002,
        18: 0.001,  # Street level - individual markers
        19: 0.0005,
        20: 0.0001,
    }
    
    @staticmethod
    def cluster_properties(properties: List[Any], zoom_level: int = 10, bounds: Dict = None) -> Dict[str, Any]:
        """
        Cluster properties based on zoom level.
        
        Args:
            properties: List of property objects
            zoom_level: Map zoom level (1-20)
            bounds: Optional map bounds {north, south, east, west}
            
        Returns:
            Dictionary with clusters and individual markers
        """
        if not properties:
            return {
                'clusters': [],
                'markers': [],
                'total_properties': 0
            }
        
        # Filter properties by bounds if provided
        if bounds:
            properties = GeoCluster._filter_by_bounds(properties, bounds)
        
        # Get grid size for this zoom level
        grid_size = GeoCluster.ZOOM_GRID_SIZES.get(zoom_level, 0.1)
        
        # At high zoom levels, show individual markers
        if zoom_level >= 15:
            return {
                'clusters': [],
                'markers': GeoCluster._create_markers(properties),
                'total_properties': len(properties)
            }
        
        # Create grid-based clusters
        grid = {}
        
        for prop in properties:
            # Calculate grid cell coordinates
            grid_lat = math.floor(prop.latitude / grid_size)
            grid_lng = math.floor(prop.longitude / grid_size)
            grid_key = f"{grid_lat},{grid_lng}"
            
            if grid_key not in grid:
                grid[grid_key] = []
            
            grid[grid_key].append(prop)
        
        # Convert grid to clusters
        clusters = []
        markers = []
        
        for grid_key, props in grid.items():
            if len(props) == 1:
                # Single property - show as marker
                markers.append(GeoCluster._create_marker(props[0]))
            else:
                # Multiple properties - create cluster
                clusters.append(GeoCluster._create_cluster(props))
        
        return {
            'clusters': clusters,
            'markers': markers,
            'total_properties': len(properties),
            'zoom_level': zoom_level,
            'grid_size': grid_size
        }
    
    @staticmethod
    def _filter_by_bounds(properties: List[Any], bounds: Dict) -> List[Any]:
        """Filter properties within map bounds."""
        filtered = []
        
        for prop in properties:
            if (bounds['south'] <= prop.latitude <= bounds['north'] and
                bounds['west'] <= prop.longitude <= bounds['east']):
                filtered.append(prop)
        
        return filtered
    
    @staticmethod
    def _create_cluster(properties: List[Any]) -> Dict[str, Any]:
        """Create a cluster from multiple properties."""
        # Calculate center point (average of all coordinates)
        center_lat = sum(p.latitude for p in properties) / len(properties)
        center_lng = sum(p.longitude for p in properties) / len(properties)
        
        # Calculate price range
        prices = [float(p.base_price_per_night) for p in properties]
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        
        # Get property types distribution
        property_types = {}
        for prop in properties:
            property_types[prop.property_type] = property_types.get(prop.property_type, 0) + 1
        
        return {
            'type': 'cluster',
            'count': len(properties),
            'center': {
                'latitude': round(center_lat, 6),
                'longitude': round(center_lng, 6)
            },
            'bounds': {
                'north': max(p.latitude for p in properties),
                'south': min(p.latitude for p in properties),
                'east': max(p.longitude for p in properties),
                'west': min(p.longitude for p in properties)
            },
            'price_range': {
                'min': round(min_price, 2),
                'max': round(max_price, 2),
                'avg': round(avg_price, 2)
            },
            'property_types': property_types,
            'property_ids': [p.id for p in properties]
        }
    
    @staticmethod
    def _create_markers(properties: List[Any]) -> List[Dict[str, Any]]:
        """Create individual markers for all properties."""
        return [GeoCluster._create_marker(prop) for prop in properties]
    
    @staticmethod
    def _create_marker(prop: Any) -> Dict[str, Any]:
        """Create a single marker from a property."""
        # Get primary image
        primary_image = None
        if hasattr(prop, 'images'):
            images = list(prop.images.all())
            for img in images:
                if img.is_primary:
                    primary_image = img.image_url
                    break
            if not primary_image and images:
                primary_image = images[0].image_url
        
        return {
            'type': 'marker',
            'id': prop.id,
            'name': prop.name,
            'position': {
                'latitude': prop.latitude,
                'longitude': prop.longitude
            },
            'property_type': prop.property_type,
            'price': str(prop.base_price_per_night),
            'currency': prop.currency,
            'bedrooms': prop.bedrooms,
            'bathrooms': prop.bathrooms,
            'city': prop.city,
            'country': prop.country,
            'image': primary_image
        }
    
    @staticmethod
    def calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points in kilometers."""
        R = 6371  # Earth's radius in km
        
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlng / 2) ** 2)
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c

