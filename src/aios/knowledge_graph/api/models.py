"""Pydantic models for API request/response validation."""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime

from ..core.models import Entity, Relation, EntityType, RelationType


class EntityCreate(BaseModel):
    """Request model for creating an entity."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type": "Person",
                "name": "John Doe",
                "attributes": {"role": "developer", "team": "backend"},
                "confidence": 0.95,
            }
        }
    )
    
    id: Optional[str] = Field(None, description="Entity ID (auto-generated if not provided)")
    type: EntityType = Field(..., description="Entity type")
    name: str = Field(..., min_length=1, max_length=500, description="Entity name")
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom attributes")
    confidence: float = Field(0.7, ge=0.0, le=1.0, description="Confidence score")


class EntityResponse(BaseModel):
    """Response model for entity data."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    type: str
    name: str
    attributes: Dict[str, Any]
    confidence: float
    created_at: datetime
    updated_at: datetime
    
    @classmethod
    def from_entity(cls, entity: Entity) -> "EntityResponse":
        """Create response from Entity object."""
        return cls(
            id=entity.id,
            type=entity.type.value,
            name=entity.name,
            attributes=entity.attributes,
            confidence=entity.confidence,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class RelationCreate(BaseModel):
    """Request model for creating a relation."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "subject_id": "Person_JohnDoe_1234",
                "relation_type": "WORKS_ON",
                "object_id": "Project_AIOS_5678",
                "confidence": 0.85,
                "weight": 1.0,
            }
        }
    )
    
    subject_id: str = Field(..., description="Subject entity ID")
    relation_type: RelationType = Field(..., description="Relation type")
    object_id: str = Field(..., description="Object entity ID")
    confidence: float = Field(0.6, ge=0.0, le=1.0, description="Confidence score")
    weight: Optional[float] = Field(1.0, ge=0.0, description="Relation weight")


class RelationResponse(BaseModel):
    """Response model for relation data."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "relation_abc123",
                "subject_id": "Person_JohnDoe_1234",
                "object_id": "Project_AIOS_5678",
                "relation_type": "WORKS_ON",
                "confidence": 0.85,
                "inferred": False,
                "created_at": "2024-01-01T00:00:00",
            }
        }
    )
    
    id: str
    subject_id: str
    object_id: str
    relation_type: str
    confidence: float
    inferred: bool
    created_at: datetime
    
    @classmethod
    def from_relation(cls, relation: Relation, subject_name: str = "", object_name: str = "") -> "RelationResponse":
        """Create response from Relation object."""
        return cls(
            id=relation.id,
            subject_id=relation.source_id,
            object_id=relation.target_id,
            relation_type=relation.type.value,
            confidence=relation.confidence,
            inferred=relation.is_inferred,
            created_at=relation.created_at,
        )


class QueryRequest(BaseModel):
    """Request model for graph query."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "MATCH (p:Person) RETURN p LIMIT 10"
            }
        }
    )
    
    query: str = Field(..., min_length=1, description="Graph query string")


class QueryResponse(BaseModel):
    """Response model for query results."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nodes": [],
                "edges": [],
                "total_count": 0,
                "execution_time": 0.123,
                "metadata": {},
            }
        }
    )
    
    nodes: List[EntityResponse]
    edges: List[RelationResponse]
    total_count: int
    execution_time: float
    metadata: Dict[str, Any]


class InferenceRequest(BaseModel):
    """Request model for inference operations."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "relation_type": "DEPENDS_ON"
            }
        }
    )
    
    relation_type: RelationType = Field(..., description="Relation type to infer")


class InferenceResponse(BaseModel):
    """Response model for inference results."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "inferred_relations": [],
                "count": 0,
            }
        }
    )
    
    inferred_relations: List[RelationResponse]
    count: int


class GraphStatsResponse(BaseModel):
    """Response model for graph statistics."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "entity_count": 100,
                "relation_count": 250,
                "entity_type_distribution": {"Person": 30, "Project": 20},
                "relation_type_distribution": {"WORKS_ON": 50, "DEPENDS_ON": 30},
            }
        }
    )
    
    entity_count: int
    relation_count: int
    entity_type_distribution: Dict[str, int]
    relation_type_distribution: Dict[str, int]


class ErrorResponse(BaseModel):
    """Response model for errors."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "detail": "Entity not found",
                "timestamp": "2024-01-01T00:00:00",
            }
        }
    )
    
    detail: str
    timestamp: datetime = Field(default_factory=datetime.now)
