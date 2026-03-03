"""Knowledge Graph SDK Client."""

import requests
from typing import List, Optional, Dict, Any
from urllib.parse import urljoin

from ..core.models import EntityType, RelationType


class KnowledgeGraphClient:
    """Python SDK client for Knowledge Graph API."""
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: Optional[str] = None,
        timeout: int = 30,
    ):
        """
        Initialize the Knowledge Graph client.
        
        Args:
            base_url: Base URL of the Knowledge Graph API
            api_key: API key for authentication (optional)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({"X-API-Key": api_key})
    
    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> requests.Response:
        """
        Make an HTTP request to the API.
        
        Args:
            method: HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments for requests
            
        Returns:
            Response object
            
        Raises:
            requests.HTTPError: If the request fails
        """
        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        kwargs.setdefault("timeout", self.timeout)
        
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response
    
    # Health check
    def health_check(self) -> Dict[str, Any]:
        """
        Check API health status.
        
        Returns:
            Health status dictionary
        """
        response = self._request("GET", "/health")
        return response.json()
    
    # Entity operations
    def create_entity(
        self,
        entity_type: EntityType,
        name: str,
        attributes: Optional[Dict[str, Any]] = None,
        confidence: float = 0.7,
        entity_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a new entity.
        
        Args:
            entity_type: Entity type
            name: Entity name
            attributes: Custom attributes
            confidence: Confidence score (0.0-1.0)
            entity_id: Optional entity ID
            
        Returns:
            Created entity data
        """
        data = {
            "type": entity_type.value if isinstance(entity_type, EntityType) else entity_type,
            "name": name,
            "attributes": attributes or {},
            "confidence": confidence,
        }
        if entity_id:
            data["id"] = entity_id
        
        response = self._request("POST", "/entities", json=data)
        return response.json()
    
    def get_entity(self, entity_id: str) -> Dict[str, Any]:
        """
        Get an entity by ID.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Entity data
        """
        response = self._request("GET", f"/entities/{entity_id}")
        return response.json()
    
    def list_entities(
        self,
        entity_type: Optional[EntityType] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """
        List entities with optional filtering.
        
        Args:
            entity_type: Filter by entity type
            limit: Maximum number of entities to return
            offset: Number of entities to skip
            
        Returns:
            List of entity data
        """
        params = {"limit": limit, "offset": offset}
        if entity_type:
            params["entity_type"] = entity_type.value if isinstance(entity_type, EntityType) else entity_type
        
        response = self._request("GET", "/entities", params=params)
        return response.json()
    
    def delete_entity(self, entity_id: str) -> None:
        """
        Delete an entity.
        
        Args:
            entity_id: Entity ID
        """
        self._request("DELETE", f"/entities/{entity_id}")
    
    # Relation operations
    def create_relation(
        self,
        subject_id: str,
        relation_type: RelationType,
        object_id: str,
        confidence: float = 0.6,
        weight: float = 1.0,
    ) -> Dict[str, Any]:
        """
        Create a new relation between entities.
        
        Args:
            subject_id: Subject entity ID
            relation_type: Relation type
            object_id: Object entity ID
            confidence: Confidence score (0.0-1.0)
            weight: Relation weight
            
        Returns:
            Created relation data
        """
        data = {
            "subject_id": subject_id,
            "relation_type": relation_type.value if isinstance(relation_type, RelationType) else relation_type,
            "object_id": object_id,
            "confidence": confidence,
            "weight": weight,
        }
        
        response = self._request("POST", "/relations", json=data)
        return response.json()
    
    def list_relations(
        self,
        relation_type: Optional[RelationType] = None,
        subject_id: Optional[str] = None,
        object_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        List relations with optional filtering.
        
        Args:
            relation_type: Filter by relation type
            subject_id: Filter by subject entity ID
            object_id: Filter by object entity ID
            limit: Maximum number of relations to return
            
        Returns:
            List of relation data
        """
        params = {"limit": limit}
        if relation_type:
            params["relation_type"] = relation_type.value if isinstance(relation_type, RelationType) else relation_type
        if subject_id:
            params["subject_id"] = subject_id
        if object_id:
            params["object_id"] = object_id
        
        response = self._request("GET", "/relations", params=params)
        return response.json()
    
    def delete_relation(self, relation_id: str) -> None:
        """
        Delete a relation.
        
        Args:
            relation_id: Relation ID
        """
        self._request("DELETE", f"/relations/{relation_id}")
    
    # Query operations
    def get_neighbors(
        self,
        entity_id: str,
        relation_type: Optional[RelationType] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get neighboring entities.
        
        Args:
            entity_id: Entity ID
            relation_type: Filter by relation type
            
        Returns:
            List of neighbor entities
        """
        params = {}
        if relation_type:
            params["relation_type"] = relation_type.value if isinstance(relation_type, RelationType) else relation_type
        
        response = self._request("GET", f"/entities/{entity_id}/neighbors", params=params)
        return response.json()
    
    # Statistics
    def get_stats(self) -> Dict[str, Any]:
        """
        Get knowledge graph statistics.
        
        Returns:
            Statistics dictionary
        """
        response = self._request("GET", "/stats")
        return response.json()
    
    # Visualization
    def get_visualization_data(
        self,
        entity_ids: Optional[List[str]] = None,
        max_nodes: int = 100,
    ) -> Dict[str, Any]:
        """
        Get graph data for visualization.
        
        Args:
            entity_ids: List of entity IDs to visualize
            max_nodes: Maximum nodes to include
            
        Returns:
            Visualization data in Cytoscape.js format
        """
        params = {"max_nodes": max_nodes}
        if entity_ids:
            params["entity_ids"] = entity_ids
        
        response = self._request("GET", "/visualization/graph", params=params)
        return response.json()
    
    def close(self):
        """Close the HTTP session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
