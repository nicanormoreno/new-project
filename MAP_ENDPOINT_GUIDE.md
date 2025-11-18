# Guía del Endpoint de Mapa con Clustering

## 🗺️ Endpoint de Visualización en Mapa

Nuevo endpoint optimizado para mostrar properties en mapas con clustering inteligente.

---

## Endpoint

```http
GET /api/v1/properties/map-view/
```

---

## ✨ Características Principales

✅ **Clustering Automático** - Agrupa propiedades cercanas según el zoom  
✅ **Sin Paginación** - Devuelve todas las propiedades visibles  
✅ **Filtros Completos** - Soporta todos los filtros del endpoint normal  
✅ **Optimizado para Mapas** - Solo datos esenciales para renderizar  
✅ **Filtrado por Bounds** - Solo propiedades en el área visible  
✅ **Revelación Progresiva** - Más detalles al hacer zoom  

---

## Parámetros

### Requeridos

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `zoom` | integer | Nivel de zoom del mapa (1-20) |

### Opcionales - Bounds del Mapa

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `north` | float | Latitud norte del área visible |
| `south` | float | Latitud sur del área visible |
| `east` | float | Longitud este del área visible |
| `west` | float | Longitud oeste del área visible |

**⚠️ Nota sobre Bounds:**
- Si envías bounds, TODOS los 4 parámetros son requeridos
- Los valores fuera de rango se **ajustan automáticamente**:
  - Latitudes se ajustan entre -90 y 90
  - Longitudes se ajustan entre -180 y 180
  - Si north ≤ south, se intercambian automáticamente

### Opcionales - Filtros (Mismos que `/properties/`)

- `property_type`, `city`, `country`
- `min_price`, `max_price`
- `bedrooms`, `min_bedrooms`
- `bathrooms`, `max_guests`
- `amenities` (separado por comas)
- `check_in`, `check_out` (YYYY-MM-DD)

---

## Niveles de Zoom y Comportamiento

| Zoom Level | Vista | Comportamiento |
|------------|-------|----------------|
| 1-6 | Mundo/Continente | Clusters muy grandes (20-10 grados) |
| 7-10 | País/Estado | Clusters medianos (1-0.1 grados) |
| 11-14 | Ciudad | Clusters pequeños (0.05-0.01 grados) |
| 15-20 | Calle | Markers individuales |

---

## Estructura de Respuesta

```json
{
  "success": true,
  "message": "Success",
  "data": {
    "clusters": [
      {
        "type": "cluster",
        "count": 15,
        "center": {
          "latitude": 25.761680,
          "longitude": -80.191790
        },
        "bounds": {
          "north": 25.8,
          "south": 25.7,
          "east": -80.1,
          "west": -80.3
        },
        "price_range": {
          "min": 100.00,
          "max": 500.00,
          "avg": 275.50
        },
        "property_types": {
          "villa": 8,
          "apartment": 5,
          "house": 2
        },
        "property_ids": [1, 5, 12, 15, ...]
      }
    ],
    "markers": [
      {
        "type": "marker",
        "id": 42,
        "name": "Luxury Beachfront Villa",
        "position": {
          "latitude": 25.761680,
          "longitude": -80.191790
        },
        "property_type": "villa",
        "price": "250.00",
        "currency": "USD",
        "bedrooms": 3,
        "bathrooms": 2.5,
        "city": "Miami",
        "country": "USA",
        "image": "https://example.com/image.jpg"
      }
    ],
    "total_properties": 47,
    "zoom_level": 12,
    "bounds_applied": true
  }
}
```

---

## Tipos de Respuesta

### 🔵 Cluster (Múltiples Propiedades)

Cuando hay varias propiedades cercanas:

```json
{
  "type": "cluster",
  "count": 15,               // Número de propiedades
  "center": {                // Centro del cluster
    "latitude": 25.761680,
    "longitude": -80.191790
  },
  "bounds": {                // Área que cubre
    "north": 25.8,
    "south": 25.7,
    "east": -80.1,
    "west": -80.3
  },
  "price_range": {           // Rango de precios
    "min": 100.00,
    "max": 500.00,
    "avg": 275.50
  },
  "property_types": {        // Distribución de tipos
    "villa": 8,
    "apartment": 5
  },
  "property_ids": [1, 5, 12] // IDs para expandir
}
```

### 📍 Marker (Propiedad Individual)

Cuando es una sola propiedad:

```json
{
  "type": "marker",
  "id": 42,
  "name": "Luxury Villa",
  "position": {
    "latitude": 25.761680,
    "longitude": -80.191790
  },
  "property_type": "villa",
  "price": "250.00",
  "currency": "USD",
  "bedrooms": 3,
  "bathrooms": 2.5,
  "city": "Miami",
  "country": "USA",
  "image": "https://example.com/image.jpg"
}
```

---

## Ejemplos de Uso

### 1. Vista Mundial (Zoom Bajo)

```bash
GET /api/v1/properties/map-view/?zoom=5
```

**Resultado:** Pocos clusters grandes cubriendo continentes

### 2. Vista de Ciudad (Zoom Medio)

```bash
GET /api/v1/properties/map-view/?zoom=12&city=Miami
```

**Resultado:** Clusters por vecindarios + algunos markers individuales

### 3. Vista de Calle (Zoom Alto)

```bash
GET /api/v1/properties/map-view/?zoom=16&north=25.8&south=25.7&east=-80.1&west=-80.2
```

**Resultado:** Solo markers individuales

### 4. Con Filtros

```bash
GET /api/v1/properties/map-view/?zoom=10&property_type=villa&min_price=200&amenities=Pool,WiFi
```

**Resultado:** Solo villas con piscina y WiFi sobre $200/noche

### 5. Con Disponibilidad

```bash
GET /api/v1/properties/map-view/?zoom=12&check_in=2025-07-01&check_out=2025-07-07
```

**Resultado:** Solo propiedades disponibles para esas fechas

---

## Integración con Google Maps

```javascript
import { MarkerClusterer } from '@googlemaps/markerclusterer';

let map;
let markers = [];
let clusterer = null;

async function loadMapData(zoom, bounds) {
  // Construir URL con parámetros
  const params = new URLSearchParams({
    zoom: zoom,
    north: bounds.getNorthEast().lat(),
    south: bounds.getSouthWest().lat(),
    east: bounds.getNorthEast().lng(),
    west: bounds.getSouthWest().lng()
  });
  
  // Obtener datos
  const response = await fetch(`/api/v1/properties/map-view/?${params}`);
  const data = await response.json();
  
  // Limpiar markers existentes
  markers.forEach(m => m.setMap(null));
  markers = [];
  
  // Agregar clusters
  data.data.clusters.forEach(cluster => {
    const marker = new google.maps.Marker({
      position: {
        lat: cluster.center.latitude,
        lng: cluster.center.longitude
      },
      map: map,
      label: {
        text: cluster.count.toString(),
        color: 'white',
        fontSize: '14px',
        fontWeight: 'bold'
      },
      icon: {
        path: google.maps.SymbolPath.CIRCLE,
        scale: 20 + (cluster.count * 2), // Tamaño basado en cantidad
        fillColor: '#4285F4',
        fillOpacity: 0.8,
        strokeColor: '#1967D2',
        strokeWeight: 2
      }
    });
    
    // Click para hacer zoom al cluster
    marker.addListener('click', () => {
      map.fitBounds(new google.maps.LatLngBounds(
        { lat: cluster.bounds.south, lng: cluster.bounds.west },
        { lat: cluster.bounds.north, lng: cluster.bounds.east }
      ));
    });
    
    markers.push(marker);
  });
  
  // Agregar markers individuales
  data.data.markers.forEach(property => {
    const marker = new google.maps.Marker({
      position: {
        lat: property.position.latitude,
        lng: property.position.longitude
      },
      map: map,
      title: property.name,
      label: {
        text: `$${property.price}`,
        color: 'white',
        fontSize: '12px'
      }
    });
    
    // InfoWindow con detalles
    const infoWindow = new google.maps.InfoWindow({
      content: `
        <div class="property-info">
          <img src="${property.image}" style="width: 200px; height: 150px; object-fit: cover;">
          <h3>${property.name}</h3>
          <p>${property.city}, ${property.country}</p>
          <p>$${property.price}/${property.currency} por noche</p>
          <p>${property.bedrooms} habitaciones, ${property.bathrooms} baños</p>
          <a href="/properties/${property.id}">Ver detalles</a>
        </div>
      `
    });
    
    marker.addListener('click', () => {
      infoWindow.open(map, marker);
    });
    
    markers.push(marker);
  });
}

// Inicializar mapa
function initMap() {
  map = new google.maps.Map(document.getElementById('map'), {
    center: { lat: 25.7617, lng: -80.1918 },
    zoom: 12
  });
  
  // Cargar datos cuando cambia el zoom o se mueve el mapa
  map.addListener('idle', () => {
    const zoom = map.getZoom();
    const bounds = map.getBounds();
    loadMapData(zoom, bounds);
  });
}
```

---

## Integración con Mapbox

```javascript
mapboxgl.accessToken = 'YOUR_TOKEN';

const map = new mapboxgl.Map({
  container: 'map',
  style: 'mapbox://styles/mapbox/streets-v11',
  center: [-80.1918, 25.7617],
  zoom: 12
});

map.on('load', updateMarkers);
map.on('moveend', updateMarkers);
map.on('zoomend', updateMarkers);

async function updateMarkers() {
  const zoom = Math.round(map.getZoom());
  const bounds = map.getBounds();
  
  const params = new URLSearchParams({
    zoom: zoom,
    north: bounds.getNorth(),
    south: bounds.getSouth(),
    east: bounds.getEast(),
    west: bounds.getWest()
  });
  
  const response = await fetch(`/api/v1/properties/map-view/?${params}`);
  const data = await response.json();
  
  // Remover markers existentes
  if (map.getLayer('clusters')) {
    map.removeLayer('clusters');
    map.removeSource('clusters');
  }
  
  // Agregar nuevos datos
  map.addSource('properties', {
    type: 'geojson',
    data: {
      type: 'FeatureCollection',
      features: [
        ...data.data.clusters.map(cluster => ({
          type: 'Feature',
          geometry: {
            type: 'Point',
            coordinates: [cluster.center.longitude, cluster.center.latitude]
          },
          properties: {
            type: 'cluster',
            count: cluster.count,
            price_avg: cluster.price_range.avg
          }
        })),
        ...data.data.markers.map(marker => ({
          type: 'Feature',
          geometry: {
            type: 'Point',
            coordinates: [marker.position.longitude, marker.position.latitude]
          },
          properties: {
            type: 'marker',
            id: marker.id,
            name: marker.name,
            price: marker.price
          }
        }))
      ]
    }
  });
  
  // Agregar capa de clusters
  map.addLayer({
    id: 'clusters',
    type: 'circle',
    source: 'properties',
    filter: ['==', ['get', 'type'], 'cluster'],
    paint: {
      'circle-color': '#4285F4',
      'circle-radius': [
        'step',
        ['get', 'count'],
        20,  // Tamaño base
        10, 30,
        25, 40
      ],
      'circle-opacity': 0.8
    }
  });
  
  // Agregar layer de markers
  map.addLayer({
    id: 'markers',
    type: 'circle',
    source: 'properties',
    filter: ['==', ['get', 'type'], 'marker'],
    paint: {
      'circle-color': '#EA4335',
      'circle-radius': 12,
      'circle-stroke-width': 2,
      'circle-stroke-color': '#ffffff'
    }
  });
}
```

---

## Integración con React Leaflet

```jsx
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import { useEffect, useState } from 'react';
import L from 'leaflet';

function MapView() {
  const [mapData, setMapData] = useState({ clusters: [], markers: [] });
  
  return (
    <MapContainer center={[25.7617, -80.1918]} zoom={12} style={{ height: '600px' }}>
      <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      <MapDataLoader onDataLoad={setMapData} />
      
      {/* Render clusters */}
      {mapData.clusters.map((cluster, idx) => (
        <ClusterMarker key={`cluster-${idx}`} cluster={cluster} />
      ))}
      
      {/* Render individual markers */}
      {mapData.markers.map((property) => (
        <PropertyMarker key={property.id} property={property} />
      ))}
    </MapContainer>
  );
}

function MapDataLoader({ onDataLoad }) {
  const map = useMap();
  
  useEffect(() => {
    async function loadData() {
      const zoom = Math.round(map.getZoom());
      const bounds = map.getBounds();
      
      const params = new URLSearchParams({
        zoom: zoom,
        north: bounds.getNorth(),
        south: bounds.getSouth(),
        east: bounds.getEast(),
        west: bounds.getWest()
      });
      
      const response = await fetch(`/api/v1/properties/map-view/?${params}`);
      const data = await response.json();
      
      onDataLoad(data.data);
    }
    
    map.on('moveend', loadData);
    map.on('zoomend', loadData);
    loadData();
    
    return () => {
      map.off('moveend', loadData);
      map.off('zoomend', loadData);
    };
  }, [map, onDataLoad]);
  
  return null;
}

function ClusterMarker({ cluster }) {
  const clusterIcon = L.divIcon({
    html: `<div class="cluster-marker" style="
      width: ${30 + cluster.count * 2}px;
      height: ${30 + cluster.count * 2}px;
      background: #4285F4;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;
      font-weight: bold;
      border: 3px solid #1967D2;
    ">${cluster.count}</div>`,
    className: 'custom-cluster-icon'
  });
  
  return (
    <Marker
      position={[cluster.center.latitude, cluster.center.longitude]}
      icon={clusterIcon}
    >
      <Popup>
        <div>
          <strong>{cluster.count} propiedades</strong>
          <p>Precio: ${cluster.price_range.min} - ${cluster.price_range.max}</p>
          <p>Promedio: ${cluster.price_range.avg}/noche</p>
        </div>
      </Popup>
    </Marker>
  );
}

function PropertyMarker({ property }) {
  const propertyIcon = L.divIcon({
    html: `<div style="
      background: #EA4335;
      color: white;
      padding: 5px 10px;
      border-radius: 15px;
      font-weight: bold;
      white-space: nowrap;
      border: 2px solid white;
      box-shadow: 0 2px 4px rgba(0,0,0,0.3);
    ">$${property.price}</div>`,
    className: 'custom-property-icon'
  });
  
  return (
    <Marker
      position={[property.position.latitude, property.position.longitude]}
      icon={propertyIcon}
    >
      <Popup>
        <div style={{ width: '200px' }}>
          {property.image && <img src={property.image} style={{ width: '100%', height: '120px', objectFit: 'cover' }} />}
          <h4>{property.name}</h4>
          <p>{property.city}, {property.country}</p>
          <p><strong>${property.price} {property.currency}/noche</strong></p>
          <p>{property.bedrooms} hab, {property.bathrooms} baños</p>
          <a href={`/properties/${property.id}`}>Ver detalles</a>
        </div>
      </Popup>
    </Marker>
  );
}
```

---

## Ventajas sobre el Endpoint Normal

| Feature | `/properties/` | `/properties/map-view/` |
|---------|---------------|-------------------------|
| **Paginación** | ✅ Sí (20 items) | ❌ No (todas las visibles) |
| **Clustering** | ❌ No | ✅ Sí (automático) |
| **Optimizado para** | Listas | Mapas |
| **Datos incluidos** | Completos | Solo esenciales |
| **Filtrado por bounds** | ❌ No | ✅ Sí |
| **Revelación progresiva** | ❌ No | ✅ Sí (con zoom) |
| **Performance** | Paginated | Optimizado |

---

## Performance

- ✅ **Rápido:** Solo datos esenciales en respuesta
- ✅ **Escalable:** Clustering reduce markers en pantalla
- ✅ **Eficiente:** Bounds filtering limita resultados
- ✅ **Optimizado:** Sin datos innecesarios para mapas

---

## Casos de Uso

1. **Mapa interactivo** en homepage
2. **Búsqueda visual** de propiedades
3. **Exploración por zona**
4. **Comparación de precios por área**
5. **Visualización de disponibilidad**

---

## Auto-Corrección de Bounds (Nuevo)

El endpoint ahora **corrige automáticamente** valores inválidos en lugar de rechazarlos:

### Ejemplos de Auto-Corrección

```bash
# ✅ Latitud fuera de rango (95) → se ajusta a 90
GET /api/v1/properties/map-view/?zoom=10&north=95&south=25&east=-80&west=-81
# Se procesa como: north=90, south=25, east=-80, west=-81

# ✅ Longitud fuera de rango (-185) → se ajusta a -180
GET /api/v1/properties/map-view/?zoom=10&north=30&south=20&east=-185&west=-190
# Se procesa como: north=30, south=20, east=-180, west=-180

# ✅ Bounds invertidos (north < south) → se intercambian
GET /api/v1/properties/map-view/?zoom=10&north=20&south=30&east=-80&west=-90
# Se procesa como: north=30, south=20, east=-80, west=-90

# ✅ Valores iguales → se agrega buffer de 0.1 grados
GET /api/v1/properties/map-view/?zoom=10&north=25&south=25&east=-80&west=-81
# Se procesa como: north=25.1, south=24.9, east=-80, west=-81
```

### Beneficios

- ✅ **Más tolerante** - No rechaza peticiones por errores mínimos
- ✅ **Mejor UX** - El mapa siempre funciona, incluso con valores edge
- ✅ **Menos errores** - Reduce fallos en producción
- ✅ **Debugging más fácil** - Las peticiones siempre procesan

### Limitaciones

⚠️ Solo se ajustan los valores, **NO** se valida lógica de negocio compleja:
- Si los bounds son extremadamente grandes, se procesarán (puede ser lento)
- Si east < west (cruza la línea internacional de fecha), se procesa como está

---

## Endpoints Relacionados

- `GET /api/v1/properties/` - Lista con paginación
- `GET /api/v1/properties/search-by-location/` - Búsqueda por radio
- `GET /api/v1/properties/map-view/` - Vista de mapa con clusters ⭐ NUEVO

---

**¡Perfecto para integrar con Google Maps, Mapbox, o Leaflet! 🗺️**

