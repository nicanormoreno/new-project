"""
Map service for property visualization with clustering.
Handles map-specific queries and clustering logic.
"""
from typing import Optional, Dict, Any
from apps.core.repositories.property_repository import PropertyRepository
from apps.core.utils.geo_clustering import GeoCluster


class MapService:
    """Service layer for map visualization."""
    
    def __init__(self):
        self.repository = PropertyRepository()
        self.clusterer = GeoCluster()
    
    def get_map_data(
        self,
        filters: Optional[Dict[str, Any]] = None,
        zoom_level: int = 10,
        bounds: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Get clustered property data for map visualization.
        
        Args:
            filters: Property filters (same as list endpoint)
            zoom_level: Map zoom level (1-20)
            bounds: Map bounds {north, south, east, west}
            
        Returns:
            Dictionary with clusters and markers
        """
        # Get all matching properties (no pagination for maps)
        queryset = self.repository.get_all(filters)
        
        # Apply amenity filters if provided
        if filters and 'amenities' in filters and filters['amenities']:
            queryset = self.repository.filter_by_amenities(queryset, filters['amenities'])
        
        # Apply geolocation filter if provided
        if filters and all(k in filters for k in ['latitude', 'longitude', 'radius_km']):
            queryset = self.repository.filter_by_location(
                filters['latitude'],
                filters['longitude'],
                filters['radius_km']
            )
        
        # Convert to list for clustering
        properties = list(queryset)
        
        # Cluster properties based on zoom level
        cluster_data = self.clusterer.cluster_properties(
            properties,
            zoom_level=zoom_level,
            bounds=bounds
        )
        
        return {
            'clusters': cluster_data['clusters'],
            'markers': cluster_data['markers'],
            'total_properties': cluster_data['total_properties'],
            'zoom_level': zoom_level,
            'bounds_applied': bounds is not None
        }

