# Knowledge Graph REST API

REST API for the AIOS Knowledge Graph System.

## Overview

The Knowledge Graph API provides a RESTful interface for managing entities, relations, and performing graph queries and inference operations.

## Getting Started

### Installation

Ensure you have the required dependencies:

```bash
pip install fastapi uvicorn pydantic
```

### Running the Server

Start the API server:

```bash
# Development mode with auto-reload
python -m aios.knowledge_graph.api.server --reload

# Production mode
python -m aios.knowledge_graph.api.server --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

### API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Authentication

The API supports API key authentication via the `X-API-Key` header.

### Development Mode

If no `KG_API_KEY` environment variable is set, the API runs in development mode and allows all requests without authentication.

### Production Mode

Set the `KG_API_KEY` environment variable:

```bash
export KG_API_KEY="your-secret-api-key"
```

Include the API key in requests:

```bash
curl -H "X-API-Key: your-secret-api-key" http://localhost:8000/entities
```

## API Endpoints

### Health Check

#### GET /
Root endpoint - returns service information.

**Response:**
```json
{
  "status": "healthy",
  "service": "Knowledge Graph API",
  "version": "1.0.0",
  "timestamp": "2024-01-01T00:00:00"
}
```

#### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00"
}
```

### Entities

#### POST /entities
Create a new entity.

**Request Body:**
```json
{
  "type": "Person",
  "name": "John Doe",
  "attributes": {
    "role": "developer",
    "team": "backend"
  },
  "confidence": 0.95
}
```

**Response:** `201 Created`
```json
{
  "id": "Person_JohnDoe_1234",
  "type": "Person",
  "name": "John Doe",
  "attributes": {
    "role": "developer",
    "team": "backend"
  },
  "confidence": 0.95,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### GET /entities/{entity_id}
Get an entity by ID.

**Response:** `200 OK`
```json
{
  "id": "Person_JohnDoe_1234",
  "type": "Person",
  "name": "John Doe",
  "attributes": {},
  "confidence": 0.95,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### GET /entities
List entities with optional filtering.

**Query Parameters:**
- `entity_type` (optional): Filter by entity type (Person, Organization, Project, etc.)
- `limit` (optional): Maximum number of entities to return (default: 100, max: 1000)
- `offset` (optional): Number of entities to skip (default: 0)

**Response:** `200 OK`
```json
[
  {
    "id": "Person_JohnDoe_1234",
    "type": "Person",
    "name": "John Doe",
    "attributes": {},
    "confidence": 0.95,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

#### DELETE /entities/{entity_id}
Delete an entity by ID.

**Response:** `204 No Content`

### Relations

#### POST /relations
Create a new relation between entities.

**Request Body:**
```json
{
  "subject_id": "Person_JohnDoe_1234",
  "relation_type": "WORKS_ON",
  "object_id": "Project_AIOS_5678",
  "confidence": 0.85,
  "weight": 1.0
}
```

**Response:** `201 Created`
```json
{
  "subject_id": "Person_JohnDoe_1234",
  "subject_name": "John Doe",
  "relation_type": "WORKS_ON",
  "object_id": "Project_AIOS_5678",
  "object_name": "AIOS",
  "confidence": 0.85,
  "weight": 1.0,
  "inferred": false,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### GET /relations
List relations with optional filtering.

**Query Parameters:**
- `relation_type` (optional): Filter by relation type
- `subject_id` (optional): Filter by subject entity ID
- `object_id` (optional): Filter by object entity ID
- `limit` (optional): Maximum number of relations to return (default: 100, max: 1000)

**Response:** `200 OK`
```json
[
  {
    "subject_id": "Person_JohnDoe_1234",
    "subject_name": "John Doe",
    "relation_type": "WORKS_ON",
    "object_id": "Project_AIOS_5678",
    "object_name": "AIOS",
    "confidence": 0.85,
    "weight": 1.0,
    "inferred": false,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

#### DELETE /relations/{subject_id}/{relation_type}/{object_id}
Delete a relation.

**Response:** `204 No Content`

### Query

#### POST /query
Execute a graph query.

**Request Body:**
```json
{
  "query": "MATCH (p:Person) RETURN p LIMIT 10"
}
```

**Response:** `200 OK`
```json
{
  "nodes": [],
  "edges": [],
  "total_count": 0,
  "execution_time": 0.123,
  "metadata": {}
}
```

#### GET /entities/{entity_id}/neighbors
Get neighboring entities.

**Query Parameters:**
- `relation_type` (optional): Filter by relation type

**Response:** `200 OK`
```json
[
  {
    "id": "Project_AIOS_5678",
    "type": "Project",
    "name": "AIOS",
    "attributes": {},
    "confidence": 0.9,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

### Inference

#### POST /inference/transitive
Perform transitive inference.

**Request Body:**
```json
{
  "relation_type": "DEPENDS_ON"
}
```

**Response:** `200 OK`
```json
{
  "inferred_relations": [],
  "count": 0
}
```

#### POST /inference/symmetric
Perform symmetric inference.

**Request Body:**
```json
{
  "relation_type": "RELATED_TO"
}
```

**Response:** `200 OK`
```json
{
  "inferred_relations": [],
  "count": 0
}
```

### Statistics

#### GET /stats
Get knowledge graph statistics.

**Response:** `200 OK`
```json
{
  "entity_count": 100,
  "relation_count": 250,
  "entity_type_distribution": {
    "Person": 30,
    "Project": 20,
    "Organization": 15
  },
  "relation_type_distribution": {
    "WORKS_ON": 50,
    "DEPENDS_ON": 30,
    "RELATED_TO": 40
  }
}
```

### Visualization

#### GET /visualization/graph
Get graph data for visualization.

**Query Parameters:**
- `entity_ids` (optional): List of entity IDs to visualize
- `max_nodes` (optional): Maximum nodes to include (default: 100, max: 1000)

**Response:** `200 OK`
```json
{
  "nodes": [
    {
      "data": {
        "id": "Person_JohnDoe_1234",
        "label": "John Doe",
        "type": "Person",
        "confidence": 0.95
      },
      "style": {
        "background-color": "#3498db"
      }
    }
  ],
  "edges": [
    {
      "data": {
        "source": "Person_JohnDoe_1234",
        "target": "Project_AIOS_5678",
        "label": "WORKS_ON",
        "confidence": 0.85
      },
      "style": {
        "line-style": "solid"
      }
    }
  ]
}
```

## Entity Types

- `Person`: Individual person
- `Organization`: Company or organization
- `Project`: Software project
- `File`: File or document
- `Concept`: Abstract concept
- `Technology`: Technology or tool
- `Task`: Task or activity
- `Event`: Event or occurrence

## Relation Types

- `BELONGS_TO`: Entity belongs to another entity
- `DEPENDS_ON`: Entity depends on another entity
- `RELATED_TO`: Entity is related to another entity
- `CREATED_BY`: Entity was created by another entity
- `WORKS_ON`: Entity works on another entity
- `USES`: Entity uses another entity
- `CONTAINS`: Entity contains another entity
- `PRECEDES`: Entity precedes another entity

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message",
  "timestamp": "2024-01-01T00:00:00"
}
```

### Common Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `204 No Content`: Resource deleted successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Missing or invalid API key
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service not initialized

## Rate Limiting

The API supports up to 100 requests per second per client.

## Examples

### Python Example

```python
import requests

BASE_URL = "http://localhost:8000"
API_KEY = "your-api-key"

headers = {"X-API-Key": API_KEY}

# Create an entity
entity_data = {
    "type": "Person",
    "name": "Alice",
    "confidence": 0.9
}
response = requests.post(f"{BASE_URL}/entities", json=entity_data, headers=headers)
entity = response.json()
print(f"Created entity: {entity['id']}")

# Get entity
response = requests.get(f"{BASE_URL}/entities/{entity['id']}")
print(response.json())

# List entities
response = requests.get(f"{BASE_URL}/entities?entity_type=Person&limit=10")
print(response.json())
```

### cURL Example

```bash
# Create entity
curl -X POST http://localhost:8000/entities \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "type": "Person",
    "name": "Alice",
    "confidence": 0.9
  }'

# Get entity
curl http://localhost:8000/entities/Person_Alice_1234

# List entities
curl "http://localhost:8000/entities?entity_type=Person&limit=10"

# Get stats
curl http://localhost:8000/stats
```

## Performance

- Entity/Relation creation: < 100ms
- Simple queries: < 500ms
- Complex queries: < 2s
- Supports 100 QPS

## Support

For issues and questions, please refer to the main Knowledge Graph documentation.
