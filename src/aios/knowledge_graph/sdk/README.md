# Knowledge Graph Python SDK

Python SDK for interacting with the Knowledge Graph API.

## Installation

```bash
pip install requests  # For sync client
pip install aiohttp   # For async client
```

## Quick Start

### Synchronous Client

```python
from aios.knowledge_graph.sdk import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType

# Initialize client
client = KnowledgeGraphClient(
    base_url="http://localhost:8000",
    api_key="your-api-key"  # Optional
)

# Create entities
person = client.create_entity(
    entity_type=EntityType.PERSON,
    name="Alice",
    attributes={"role": "developer"},
    confidence=0.9
)

project = client.create_entity(
    entity_type=EntityType.PROJECT,
    name="AIOS",
    confidence=0.95
)

# Create relation
relation = client.create_relation(
    subject_id=person["id"],
    relation_type=RelationType.WORKS_ON,
    object_id=project["id"],
    confidence=0.85
)

# Query entities
entities = client.list_entities(entity_type=EntityType.PERSON, limit=10)

# Get neighbors
neighbors = client.get_neighbors(person["id"])

# Get statistics
stats = client.get_stats()
print(f"Total entities: {stats['entity_count']}")
print(f"Total relations: {stats['relation_count']}")

# Close client
client.close()
```

### Async Client

```python
import asyncio
from aios.knowledge_graph.sdk import AsyncKnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType

async def main():
    # Initialize async client
    async with AsyncKnowledgeGraphClient(
        base_url="http://localhost:8000",
        api_key="your-api-key"
    ) as client:
        # Create entity
        person = await client.create_entity(
            entity_type=EntityType.PERSON,
            name="Bob",
            confidence=0.9
        )
        
        # List entities
        entities = await client.list_entities(limit=10)
        
        # Get stats
        stats = await client.get_stats()
        print(stats)

# Run async code
asyncio.run(main())
```

### Context Manager

Both clients support context managers for automatic resource cleanup:

```python
# Sync
with KnowledgeGraphClient() as client:
    entities = client.list_entities()

# Async
async with AsyncKnowledgeGraphClient() as client:
    entities = await client.list_entities()
```

## API Reference

### KnowledgeGraphClient

#### Initialization

```python
client = KnowledgeGraphClient(
    base_url="http://localhost:8000",  # API base URL
    api_key=None,                       # Optional API key
    timeout=30                          # Request timeout in seconds
)
```

#### Entity Operations

##### create_entity

Create a new entity in the knowledge graph.

```python
entity = client.create_entity(
    entity_type=EntityType.PERSON,
    name="John Doe",
    attributes={"role": "developer", "team": "backend"},
    confidence=0.95,
    entity_id=None  # Optional custom ID
)
```

**Parameters:**
- `entity_type` (EntityType): Entity type
- `name` (str): Entity name
- `attributes` (dict, optional): Custom attributes
- `confidence` (float): Confidence score (0.0-1.0), default 0.7
- `entity_id` (str, optional): Custom entity ID

**Returns:** Dictionary with entity data

##### get_entity

Get an entity by ID.

```python
entity = client.get_entity("entity_id_123")
```

**Parameters:**
- `entity_id` (str): Entity ID

**Returns:** Dictionary with entity data

##### list_entities

List entities with optional filtering.

```python
entities = client.list_entities(
    entity_type=EntityType.PERSON,
    limit=100,
    offset=0
)
```

**Parameters:**
- `entity_type` (EntityType, optional): Filter by entity type
- `limit` (int): Maximum number of entities (default 100)
- `offset` (int): Number of entities to skip (default 0)

**Returns:** List of entity dictionaries

##### delete_entity

Delete an entity.

```python
client.delete_entity("entity_id_123")
```

**Parameters:**
- `entity_id` (str): Entity ID

#### Relation Operations

##### create_relation

Create a new relation between entities.

```python
relation = client.create_relation(
    subject_id="entity_1",
    relation_type=RelationType.WORKS_ON,
    object_id="entity_2",
    confidence=0.85,
    weight=1.0
)
```

**Parameters:**
- `subject_id` (str): Subject entity ID
- `relation_type` (RelationType): Relation type
- `object_id` (str): Object entity ID
- `confidence` (float): Confidence score (0.0-1.0), default 0.6
- `weight` (float): Relation weight, default 1.0

**Returns:** Dictionary with relation data

##### list_relations

List relations with optional filtering.

```python
relations = client.list_relations(
    relation_type=RelationType.WORKS_ON,
    subject_id="entity_1",
    object_id="entity_2",
    limit=100
)
```

**Parameters:**
- `relation_type` (RelationType, optional): Filter by relation type
- `subject_id` (str, optional): Filter by subject entity ID
- `object_id` (str, optional): Filter by object entity ID
- `limit` (int): Maximum number of relations (default 100)

**Returns:** List of relation dictionaries

##### delete_relation

Delete a relation.

```python
client.delete_relation("relation_id_123")
```

**Parameters:**
- `relation_id` (str): Relation ID

#### Query Operations

##### get_neighbors

Get neighboring entities of a given entity.

```python
neighbors = client.get_neighbors(
    entity_id="entity_1",
    relation_type=RelationType.WORKS_ON
)
```

**Parameters:**
- `entity_id` (str): Entity ID
- `relation_type` (RelationType, optional): Filter by relation type

**Returns:** List of neighbor entity dictionaries

#### Statistics

##### get_stats

Get knowledge graph statistics.

```python
stats = client.get_stats()
```

**Returns:** Dictionary with statistics:
- `entity_count`: Total number of entities
- `relation_count`: Total number of relations
- `entity_type_distribution`: Count by entity type
- `relation_type_distribution`: Count by relation type

#### Visualization

##### get_visualization_data

Get graph data for visualization.

```python
viz_data = client.get_visualization_data(
    entity_ids=["entity_1", "entity_2"],
    max_nodes=100
)
```

**Parameters:**
- `entity_ids` (list, optional): List of entity IDs to visualize
- `max_nodes` (int): Maximum nodes to include (default 100)

**Returns:** Dictionary with visualization data in Cytoscape.js format

#### Utility Methods

##### health_check

Check API health status.

```python
health = client.health_check()
```

**Returns:** Dictionary with health status

##### close

Close the HTTP session.

```python
client.close()
```

## Entity Types

Available entity types:
- `EntityType.PERSON`: Individual person
- `EntityType.ORGANIZATION`: Company or organization
- `EntityType.PROJECT`: Software project
- `EntityType.FILE`: File or document
- `EntityType.CONCEPT`: Abstract concept
- `EntityType.TECHNOLOGY`: Technology or tool
- `EntityType.TASK`: Task or activity
- `EntityType.EVENT`: Event or occurrence

## Relation Types

Available relation types:
- `RelationType.BELONGS_TO`: Entity belongs to another entity
- `RelationType.DEPENDS_ON`: Entity depends on another entity
- `RelationType.RELATED_TO`: Entity is related to another entity
- `RelationType.CREATED_BY`: Entity was created by another entity
- `RelationType.WORKS_ON`: Entity works on another entity
- `RelationType.USES`: Entity uses another entity
- `RelationType.CONTAINS`: Entity contains another entity
- `RelationType.PRECEDES`: Entity precedes another entity

## Error Handling

The SDK raises `requests.HTTPError` (sync) or `aiohttp.ClientError` (async) for API errors:

```python
from requests.exceptions import HTTPError

try:
    entity = client.get_entity("nonexistent_id")
except HTTPError as e:
    if e.response.status_code == 404:
        print("Entity not found")
    else:
        print(f"API error: {e}")
```

## Examples

### Complete Workflow

```python
from aios.knowledge_graph.sdk import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType

with KnowledgeGraphClient(base_url="http://localhost:8000") as client:
    # Create a project
    project = client.create_entity(
        entity_type=EntityType.PROJECT,
        name="Knowledge Graph System",
        attributes={"status": "active"},
        confidence=0.95
    )
    
    # Create team members
    alice = client.create_entity(
        entity_type=EntityType.PERSON,
        name="Alice",
        attributes={"role": "lead developer"},
        confidence=0.9
    )
    
    bob = client.create_entity(
        entity_type=EntityType.PERSON,
        name="Bob",
        attributes={"role": "backend developer"},
        confidence=0.9
    )
    
    # Create relations
    client.create_relation(
        subject_id=alice["id"],
        relation_type=RelationType.WORKS_ON,
        object_id=project["id"],
        confidence=0.95
    )
    
    client.create_relation(
        subject_id=bob["id"],
        relation_type=RelationType.WORKS_ON,
        object_id=project["id"],
        confidence=0.95
    )
    
    # Query project team
    team_members = client.get_neighbors(
        entity_id=project["id"],
        relation_type=RelationType.WORKS_ON
    )
    
    print(f"Project team has {len(team_members)} members")
    
    # Get statistics
    stats = client.get_stats()
    print(f"Total entities: {stats['entity_count']}")
    print(f"Total relations: {stats['relation_count']}")
```

### Batch Operations

```python
# Create multiple entities
entities = []
for i in range(10):
    entity = client.create_entity(
        entity_type=EntityType.TASK,
        name=f"Task {i}",
        confidence=0.8
    )
    entities.append(entity)

# Create relations between tasks
for i in range(len(entities) - 1):
    client.create_relation(
        subject_id=entities[i]["id"],
        relation_type=RelationType.PRECEDES,
        object_id=entities[i + 1]["id"],
        confidence=0.9
    )
```

## Support

For issues and questions, please refer to the main Knowledge Graph documentation.
