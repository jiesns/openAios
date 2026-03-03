"""Async Knowledge Graph SDK Client."""

import aiohttp
from typing import List, Optional, Dict, Any
from urllib.parse import urljoin

from ..core.models import EntityType, RelationType


class AsyncKnowledgeGraphClient:
    """Async Python SDK client for Knowledge Graph API."""
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: Optional[str] = None,
        timeout: int = 30,
    ):
        """
        Initialize the async Knowledge Graph client.
        
        Args:
            base_url: Base URL of the Knowledge Graph API
            api_key: API key for authentication (optional)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            headers = {}
            if self.api_key:
                headers["X-API-Key"] = self.api_key
            self._session = aiohttp.ClientSession(headers=headers, timeout=self.timeout)
        return self._session
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> aiohttp.ClientResponse:
        """
        Make an async HTTP request to the API.
        
        Args:
            method: HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments for aiohttp
            
        Returns:
            Response object
            
        Raises:
            aiohttp.ClientError: If the request fails
        """
        session = await self._get_session()
        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        
        async with session.request(method, url, **kwargs) as response:
            response.raise_for_status()
            return await response.json()
    
    # Health check
    async def health_check(self) -> Dict[str, Any]:
        """Check API health status."""
        return await self._request("GET", "/health")
    
    # Entity operations
    async def create_entity(
        self,
        entity_type: EntityType,
        name: str,
        attributes: Optional[Dict[str, Any]] = None,
        confidence: float = 0.7,
        entity_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a new entity."""
        data = {
            "type": entity_type.value if isinstance(entity_type, EntityType) else entity_type,
            "name": name,
            "attributes": attributes or {},
            "confidence": confidence,
        }
        if entity_id:
            data["id"] = entity_id
        
        return await self._request("POST", "/entities", json=data)
    
    async def get_entity(self, entity_id: str) -> Dict[str, Any]:
        """Get an entity by ID."""
        return await self._request("GET", f"/entities/{entity_id}")
    
    async def list_entities(
        self,
        entity_type: Optional[EntityType] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List entities with optional filtering."""
        params = {"limit": limit, "offset": offset}
        if entity_type:
            params["entity_type"] = entity_type.value if isinstance(entity_type, EntityType) else entity_type
        
        return await self._request("GET", "/entities", params=params)
    
    async def delete_entity(self, entity_id: str) -> None:
        """Delete an entity."""
        await self._request("DELETE", f"/entities/{entity_id}")
    
    # Relation operations
    async def create_relation(
        self,
        subject_id: str,
        relation_type: RelationType,
        object_id: str,
        confidence: float = 0.6,
        weight: float = 1.0,
    ) -> Dict[str, Any]:
        """Create a new relation between entities."""
        data = {
            "subject_id": subject_id,
            "relation_type": relation_type.value if isinstance(relation_type, RelationType) else relation_type,
            "object_id": object_id,
            "confidence": confidence,
            "weight": weight,
        }
        
        return await self._request("POST", "/relations", json=data)
    
    async def list_relations(
        self,
        relation_type: Optional[RelationType] = None,
        subject_id: Optional[str] = None,
        object_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """List relations with optional filtering."""
        params = {"limit": limit}
        if relation_type:
            params["relation_type"] = relation_type.value if isinstance(relation_type, RelationType) else relation_type
        if subject_id:
            params["subject_id"] = subject_id
        if object_id:
            params["object_id"] = object_id
        
        return await self._request("GET", "/relations", params=params)
    
    async def delete_relation(self, relation_id: str) -> None:
        """Delete a relation."""
        await self._request("DELETE", f"/relations/{relation_id}")
    
    # Query operations
    async def get_neighbors(
        self,
        entity_id: str,
        relation_type: Optional[RelationType] = None,
    ) -> List[Dict[str, Any]]:
        """Get neighboring entities."""
        params = {}
        if relation_type:
            params["relation_type"] = relation_type.value if isinstance(relation_type, RelationType) else relation_type
        
        return await self._request("GET", f"/entities/{entity_id}/neighbors", params=params)
    
    # Statistics
    async def get_stats(self) -> Dict[str, Any]:
        """Get knowledge graph statistics."""
        return await self._request("GET", "/stats")
    
    # Visualization
    async def get_visualization_data(
        self,
        entity_ids: Optional[List[str]] = None,
        max_nodes: int = 100,
    ) -> Dict[str, Any]:
        """Get graph data for visualization."""
        params = {"max_nodes": max_nodes}
        if entity_ids:
            params["entity_ids"] = entity_ids
        
        return await self._request("GET", "/visualization/graph", params=params)
    
    async def close(self):
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
