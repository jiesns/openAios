"""Tests for Knowledge Graph REST API."""

import pytest
from fastapi.testclient import TestClient

from ..api.app import app
from ..api import app as api_module
from ..core.manager import KnowledgeGraphManager


@pytest.fixture
def client():
    """Create test client with lifespan context."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def setup_graph():
    """Setup graph before each test."""
    # Ensure the global manager is initialized
    api_module.kg_manager = KnowledgeGraphManager(enable_extraction=False)
    yield
    # Cleanup after test
    if api_module.kg_manager:
        api_module.kg_manager = None


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "Knowledge Graph API"
        assert "version" in data
        assert "timestamp" in data
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


class TestEntityEndpoints:
    """Tests for entity endpoints."""

    def test_create_entity(self, client):
        """Test creating an entity."""
        entity_data = {
            "type": "Person",
            "name": "John Doe",
            "attributes": {"role": "developer"},
            "confidence": 0.95,
        }
        response = client.post("/entities", json=entity_data)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "John Doe"
        assert data["type"] == "Person"
        assert data["confidence"] == 0.95
        assert "id" in data
        assert "created_at" in data
    
    def test_get_entity(self, client):
        """Test getting an entity by ID."""
        # Create entity first
        entity_data = {"type": "Person", "name": "Alice", "confidence": 0.9}
        create_response = client.post("/entities", json=entity_data)
        entity_id = create_response.json()["id"]
        
        # Get entity
        response = client.get(f"/entities/{entity_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == entity_id
        assert data["name"] == "Alice"
    
    def test_get_nonexistent_entity(self, client):
        """Test getting a nonexistent entity."""
        response = client.get("/entities/nonexistent_id")
        assert response.status_code == 404
    
    def test_list_entities(self, client):
        """Test listing entities."""
        # Create multiple entities
        for i in range(5):
            entity_data = {"type": "Person", "name": f"Person{i}", "confidence": 0.8}
            client.post("/entities", json=entity_data)
        
        # List all entities
        response = client.get("/entities")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
    
    def test_list_entities_with_filter(self, client):
        """Test listing entities with type filter."""
        # Create entities of different types
        client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9})
        client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95})
        
        # Filter by type
        response = client.get("/entities?entity_type=Person")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["type"] == "Person"
    
    def test_list_entities_with_pagination(self, client):
        """Test listing entities with pagination."""
        # Create 10 entities
        for i in range(10):
            client.post("/entities", json={"type": "Person", "name": f"Person{i}", "confidence": 0.8})
        
        # Get first page
        response = client.get("/entities?limit=5&offset=0")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        
        # Get second page
        response = client.get("/entities?limit=5&offset=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
    
    def test_delete_entity(self, client):
        """Test deleting an entity."""
        # Create entity
        entity_data = {"type": "Person", "name": "Bob", "confidence": 0.85}
        create_response = client.post("/entities", json=entity_data)
        entity_id = create_response.json()["id"]
        
        # Delete entity
        response = client.delete(f"/entities/{entity_id}")
        assert response.status_code == 204
        
        # Verify deletion
        get_response = client.get(f"/entities/{entity_id}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_entity(self, client):
        """Test deleting a nonexistent entity."""
        response = client.delete("/entities/nonexistent_id")
        assert response.status_code == 404


class TestRelationEndpoints:
    """Tests for relation endpoints."""
    
    def test_create_relation(self, client):
        """Test creating a relation."""
        # Create entities
        person_data = {"type": "Person", "name": "Alice", "confidence": 0.9}
        project_data = {"type": "Project", "name": "AIOS", "confidence": 0.95}
        person_response = client.post("/entities", json=person_data)
        project_response = client.post("/entities", json=project_data)
        
        person_id = person_response.json()["id"]
        project_id = project_response.json()["id"]
        
        # Create relation
        relation_data = {
            "subject_id": person_id,
            "relation_type": "WORKS_ON",
            "object_id": project_id,
            "confidence": 0.85,
        }
        response = client.post("/relations", json=relation_data)
        assert response.status_code == 201
        data = response.json()
        assert data["subject_id"] == person_id
        assert data["object_id"] == project_id
        assert data["relation_type"] == "WORKS_ON"
    
    def test_create_relation_with_nonexistent_entity(self, client):
        """Test creating a relation with nonexistent entity."""
        relation_data = {
            "subject_id": "nonexistent1",
            "relation_type": "WORKS_ON",
            "object_id": "nonexistent2",
            "confidence": 0.85,
        }
        response = client.post("/relations", json=relation_data)
        assert response.status_code == 404
    
    def test_list_relations(self, client):
        """Test listing relations."""
        # Create entities and relations
        person_response = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9})
        project_response = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95})
        
        person_id = person_response.json()["id"]
        project_id = project_response.json()["id"]
        
        relation_data = {
            "subject_id": person_id,
            "relation_type": "WORKS_ON",
            "object_id": project_id,
            "confidence": 0.85,
        }
        client.post("/relations", json=relation_data)
        
        # List relations
        response = client.get("/relations")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
    
    def test_list_relations_with_filter(self, client):
        """Test listing relations with filters."""
        # Create entities
        person_response = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9})
        project_response = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95})
        
        person_id = person_response.json()["id"]
        project_id = project_response.json()["id"]
        
        # Create relation
        relation_data = {
            "subject_id": person_id,
            "relation_type": "WORKS_ON",
            "object_id": project_id,
            "confidence": 0.85,
        }
        client.post("/relations", json=relation_data)
        
        # Filter by subject
        response = client.get(f"/relations?subject_id={person_id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["subject_id"] == person_id
    
    def test_delete_relation(self, client):
        """Test deleting a relation."""
        # Create entities and relation
        person_response = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9})
        project_response = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95})
        
        person_id = person_response.json()["id"]
        project_id = project_response.json()["id"]
        
        relation_response = client.post("/relations", json={
            "subject_id": person_id,
            "relation_type": "WORKS_ON",
            "object_id": project_id,
            "confidence": 0.85,
        })
        relation_id = relation_response.json()["id"]
        
        # Delete relation
        response = client.delete(f"/relations/{relation_id}")
        assert response.status_code == 204


class TestQueryEndpoints:
    """Tests for query endpoints."""
    
    def test_get_neighbors(self, client):
        """Test getting neighbors."""
        # Create entities and relation
        person_response = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9})
        project_response = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95})
        
        person_id = person_response.json()["id"]
        project_id = project_response.json()["id"]
        
        relation_data = {
            "subject_id": person_id,
            "relation_type": "WORKS_ON",
            "object_id": project_id,
            "confidence": 0.85,
        }
        client.post("/relations", json=relation_data)
        
        # Get neighbors
        response = client.get(f"/entities/{person_id}/neighbors")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1


class TestInferenceEndpoints:
    """Tests for inference endpoints."""
    
    def test_inference_not_implemented(self, client):
        """Test that inference endpoints are not yet implemented."""
        # These will be implemented in Task 12
        pass


class TestStatisticsEndpoints:
    """Tests for statistics endpoints."""
    
    def test_get_stats(self, client):
        """Test getting graph statistics."""
        # Create some entities and relations
        person = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9}).json()
        project = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95}).json()
        
        client.post("/relations", json={
            "subject_id": person["id"],
            "relation_type": "WORKS_ON",
            "object_id": project["id"],
            "confidence": 0.85,
        })
        
        # Get stats
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["entity_count"] >= 2
        assert data["relation_count"] >= 1
        assert "entity_type_distribution" in data
        assert "relation_type_distribution" in data


class TestVisualizationEndpoints:
    """Tests for visualization endpoints."""
    
    def test_get_visualization_data(self, client):
        """Test getting visualization data."""
        # Create entities and relations
        person = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9}).json()
        project = client.post("/entities", json={"type": "Project", "name": "AIOS", "confidence": 0.95}).json()
        
        client.post("/relations", json={
            "subject_id": person["id"],
            "relation_type": "WORKS_ON",
            "object_id": project["id"],
            "confidence": 0.85,
        })
        
        # Get visualization data
        response = client.get("/visualization/graph")
        assert response.status_code == 200
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
        assert len(data["nodes"]) >= 2
        assert len(data["edges"]) >= 1
    
    def test_get_visualization_data_with_filter(self, client):
        """Test getting visualization data with entity filter."""
        # Create entities
        person = client.post("/entities", json={"type": "Person", "name": "Alice", "confidence": 0.9}).json()
        
        # Get visualization data for specific entity
        response = client.get(f"/visualization/graph?entity_ids={person['id']}")
        assert response.status_code == 200
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
