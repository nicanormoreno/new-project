# Ejemplos de Auto-Corrección de Bounds

Este documento muestra cómo el endpoint `/api/v1/properties/map-view/` **auto-corrige** valores inválidos de bounds.

---

## ✅ Casos de Auto-Corrección

### 1. Latitud Fuera de Rango

```bash
# Solicitud con latitud north=95 (fuera del rango -90 a 90)
GET /api/v1/properties/map-view/?zoom=10&north=95&south=25&east=-80&west=-81

# ✅ Se auto-corrige a:
# north=90, south=25, east=-80, west=-81
```

**Explicación:** La latitud máxima es 90°, así que se ajusta automáticamente.

---

### 2. Longitud Fuera de Rango

```bash
# Solicitud con longitudes fuera del rango -180 a 180
GET /api/v1/properties/map-view/?zoom=10&north=30&south=20&east=200&west=-190

# ✅ Se auto-corrige a:
# north=30, south=20, east=180, west=-180
```

**Explicación:** Las longitudes se ajustan a los límites válidos (-180 a 180).

---

### 3. Bounds Invertidos (North < South)

```bash
# Solicitud con north menor que south (invertidos)
GET /api/v1/properties/map-view/?zoom=10&north=20&south=30&east=-80&west=-90

# ✅ Se auto-corrige a:
# north=30, south=20, east=-80, west=-90
```

**Explicación:** El sistema detecta que están invertidos y los intercambia automáticamente.

---

### 4. Valores Iguales (North = South)

```bash
# Solicitud con north igual a south
GET /api/v1/properties/map-view/?zoom=10&north=25&south=25&east=-80&west=-81

# ✅ Se auto-corrige a:
# north=25.1, south=24.9, east=-80, west=-81
```

**Explicación:** Se agrega un buffer de 0.1 grados para crear un área de búsqueda válida.

---

### 5. Múltiples Correcciones Simultáneas

```bash
# Solicitud con múltiples problemas
GET /api/v1/properties/map-view/?zoom=10&north=100&south=50&east=200&west=-200

# ✅ Se auto-corrige a:
# north=90, south=50, east=180, west=-180
```

**Explicación:** El sistema aplica todas las correcciones necesarias en una sola operación.

---

## ❌ Casos que AÚN Fallan

### 1. Bounds Incompletos

```bash
# ❌ ERROR: Falta east y west
GET /api/v1/properties/map-view/?zoom=10&north=30&south=20

# Respuesta:
{
  "success": false,
  "message": "Incomplete map bounds",
  "data": {
    "bounds": "When providing bounds, all parameters are required: east, west missing"
  }
}
```

**Razón:** Si envías bounds, TODOS los 4 parámetros son obligatorios.

---

### 2. Valores No Numéricos

```bash
# ❌ ERROR: Valores no son números
GET /api/v1/properties/map-view/?zoom=10&north=abc&south=25&east=-80&west=-81

# Respuesta:
{
  "success": false,
  "message": "Invalid map bounds",
  "data": {
    "bounds": "Latitude/longitude values must be valid numbers: could not convert string to float: 'abc'"
  }
}
```

**Razón:** Los valores deben ser números válidos (int o float).

---

## 🧪 Prueba en tu Terminal

```bash
# Base URL
BASE_URL="http://localhost:8000/api/v1/properties/map-view"

# 1. Test: Latitud fuera de rango
curl "${BASE_URL}/?zoom=10&north=95&south=25&east=-80&west=-81"

# 2. Test: Bounds invertidos
curl "${BASE_URL}/?zoom=10&north=20&south=30&east=-80&west=-81"

# 3. Test: Valores iguales
curl "${BASE_URL}/?zoom=10&north=25&south=25&east=-80&west=-81"

# 4. Test: Sin bounds (válido)
curl "${BASE_URL}/?zoom=10"

# 5. Test: Bounds incompletos (ERROR esperado)
curl "${BASE_URL}/?zoom=10&north=30&south=20"
```

---

## 🎯 Resumen de Reglas

| Problema | Acción |
|----------|--------|
| **Latitud > 90** | Se ajusta a 90 |
| **Latitud < -90** | Se ajusta a -90 |
| **Longitud > 180** | Se ajusta a 180 |
| **Longitud < -180** | Se ajusta a -180 |
| **North < South** | Se intercambian |
| **North = South** | Se agrega buffer de ±0.1° |
| **Bounds parciales** | ❌ ERROR (requiere los 4) |
| **Valores no numéricos** | ❌ ERROR |

---

## 💡 Beneficios

1. **Más robusto:** El API no falla por errores menores
2. **Mejor UX:** Los usuarios ven resultados incluso con inputs imperfectos
3. **Menos debugging:** Menos errores en producción
4. **Frontend más simple:** No necesitas validación exhaustiva en el cliente

---

## ⚠️ Consideraciones de Seguridad

- ✅ Los valores se ajustan, pero NO se modifican arbitrariamente
- ✅ Solo se aplican correcciones matemáticas simples (clamping, swapping)
- ✅ No hay lógica de negocio compleja en la corrección
- ✅ Los errores genuinos (valores no numéricos) siguen rechazándose
- ✅ Cumple con OWASP: validación de entrada + sanitización

---

## 🔗 Ver También

- [MAP_ENDPOINT_GUIDE.md](MAP_ENDPOINT_GUIDE.md) - Guía completa del endpoint
- [FRONTEND_INTEGRATION_GUIDE.md](FRONTEND_INTEGRATION_GUIDE.md) - Integración con frontend

