"""FastAPI application for Knowledge Graph REST API."""

from fastapi import FastAPI, HTTPException, Query, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import logging

from ..core.manager import KnowledgeGraphManager
from ..core.models import Entity, Relation, EntityType, RelationType
from .models import (
    EntityCreate,
    EntityResponse,
    RelationCreate,
    RelationResponse,
    GraphStatsResponse,
)
from .auth import verify_api_key, require_write_permission, Permission

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global knowledge graph manager instance
kg_manager: Optional[KnowledgeGraphManager] = None

# Get visualization directory
VISUALIZATION_DIR = Path(__file__).parent.parent / "visualization"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    global kg_manager
    # Startup
    kg_manager = KnowledgeGraphManager(enable_extraction=False)
    logger.info("Knowledge Graph API started successfully")
    yield
    # Shutdown
    if kg_manager:
        try:
            kg_manager.save()
            logger.info("Knowledge graph saved successfully")
        except Exception as e:
            logger.error(f"Failed to save knowledge graph: {e}")
    logger.info("Knowledge Graph API shut down")


# Create FastAPI app
app = FastAPI(
    title="Knowledge Graph API",
    description="REST API for AIOS Knowledge Graph System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - health check."""
    return {
        "status": "healthy",
        "service": "Knowledge Graph API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# Entity endpoints
@app.post(
    "/entities",
    response_model=EntityResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Entities"],
)
async def create_entity(
    entity: EntityCreate,
    api_key: str = Depends(require_write_permission),
):
    """Create a new entity in the knowledge graph."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        new_entity = Entity(
            id=entity.id or Entity.generate_id(),
            type=entity.type,
            name=entity.name,
            attributes=entity.attributes or {},
            confidence=entity.confidence,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        
        kg_manager.add_entity(new_entity)
        return EntityResponse.from_entity(new_entity)
    
    except Exception as e:
        logger.error(f"Error creating entity: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@app.get("/entities/{entity_id}", response_model=EntityResponse, tags=["Entities"])
async def get_entity(entity_id: str):
    """Get an entity by ID."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    entity = kg_manager.get_entity(entity_id)
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Entity with ID '{entity_id}' not found",
        )
    
    return EntityResponse.from_entity(entity)


@app.get("/entities", response_model=List[EntityResponse], tags=["Entities"])
async def list_entities(
    entity_type: Optional[EntityType] = Query(None, description="Filter by entity type"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of entities to return"),
    offset: int = Query(0, ge=0, description="Number of entities to skip"),
):
    """List entities with optional filtering."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        if entity_type:
            all_entities = kg_manager.get_entities_by_type(entity_type)
        else:
            stats = kg_manager.get_stats()
            all_entities = []
            for etype in EntityType:
                all_entities.extend(kg_manager.get_entities_by_type(etype))
        
        paginated = all_entities[offset : offset + limit]
        return [EntityResponse.from_entity(e) for e in paginated]
    
    except Exception as e:
        logger.error(f"Error listing entities: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@app.delete("/entities/{entity_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Entities"])
async def delete_entity(
    entity_id: str,
    api_key: str = Depends(require_write_permission),
):
    """Delete an entity by ID."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    entity = kg_manager.get_entity(entity_id)
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Entity with ID '{entity_id}' not found",
        )
    
    kg_manager.delete_entity(entity_id)
    return None


# Relation endpoints
@app.post(
    "/relations",
    response_model=RelationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Relations"],
)
async def create_relation(
    relation: RelationCreate,
    api_key: str = Depends(require_write_permission),
):
    """Create a new relation between entities."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        subject = kg_manager.get_entity(relation.subject_id)
        obj = kg_manager.get_entity(relation.object_id)
        
        if subject is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subject entity '{relation.subject_id}' not found",
            )
        if obj is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Object entity '{relation.object_id}' not found",
            )
        
        new_relation = Relation(
            id=Relation.generate_id(),
            source_id=relation.subject_id,
            target_id=relation.object_id,
            type=relation.relation_type,
            confidence=relation.confidence,
            is_inferred=False,
            created_at=datetime.now(),
        )
        
        kg_manager.add_relation(new_relation)
        return RelationResponse.from_relation(new_relation)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating relation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@app.get("/relations", response_model=List[RelationResponse], tags=["Relations"])
async def list_relations(
    relation_type: Optional[RelationType] = Query(None, description="Filter by relation type"),
    subject_id: Optional[str] = Query(None, description="Filter by subject entity ID"),
    object_id: Optional[str] = Query(None, description="Filter by object entity ID"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of relations to return"),
):
    """List relations with optional filtering."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        if relation_type:
            all_relations = kg_manager.get_relations_by_type(relation_type)
        else:
            all_relations = []
            for rtype in RelationType:
                all_relations.extend(kg_manager.get_relations_by_type(rtype))
        
        if subject_id:
            all_relations = [r for r in all_relations if r.source_id == subject_id]
        if object_id:
            all_relations = [r for r in all_relations if r.target_id == object_id]
        
        limited = all_relations[:limit]
        return [RelationResponse.from_relation(r) for r in limited]
    
    except Exception as e:
        logger.error(f"Error listing relations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


@app.delete(
    "/relations/{relation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Relations"],
)
async def delete_relation(
    relation_id: str,
    api_key: str = Depends(require_write_permission),
):
    """Delete a relation."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    relation = kg_manager.get_relation(relation_id)
    if relation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relation not found",
        )
    
    kg_manager.delete_relation(relation_id)
    return None


# Query endpoints
@app.get("/entities/{entity_id}/neighbors", response_model=List[EntityResponse], tags=["Query"])
async def get_neighbors(
    entity_id: str,
    relation_type: Optional[RelationType] = Query(None, description="Filter by relation type"),
):
    """Get neighboring entities of a given entity."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    entity = kg_manager.get_entity(entity_id)
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Entity with ID '{entity_id}' not found",
        )
    
    try:
        neighbors = kg_manager.get_neighbors(entity_id, relation_type)
        return [EntityResponse.from_entity(e) for e in neighbors]
    
    except Exception as e:
        logger.error(f"Error getting neighbors: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


# Statistics endpoints
@app.get("/stats", response_model=GraphStatsResponse, tags=["Statistics"])
async def get_stats():
    """Get knowledge graph statistics."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        stats = kg_manager.get_stats()
        return GraphStatsResponse(
            entity_count=stats["entity_count"],
            relation_count=stats["relation_count"],
            entity_type_distribution=stats.get("entity_types", {}),
            relation_type_distribution=stats.get("relation_types", {}),
        )
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


# Visualization endpoints
@app.get("/visualization/graph", tags=["Visualization"])
async def get_visualization_data(
    entity_ids: Optional[List[str]] = Query(None, description="Entity IDs to visualize"),
    max_nodes: int = Query(100, ge=1, le=1000, description="Maximum nodes to include"),
):
    """Get graph data for visualization."""
    if kg_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Knowledge graph manager not initialized",
        )
    
    try:
        if entity_ids:
            entities = [kg_manager.get_entity(eid) for eid in entity_ids]
            entities = [e for e in entities if e is not None]
        else:
            entities = []
            for etype in EntityType:
                entities.extend(kg_manager.get_entities_by_type(etype))
            entities = entities[:max_nodes]
        
        entity_id_set = {e.id for e in entities}
        all_relations = []
        for rtype in RelationType:
            all_relations.extend(kg_manager.get_relations_by_type(rtype))
        
        relations = [
            r for r in all_relations
            if r.source_id in entity_id_set and r.target_id in entity_id_set
        ]
        
        nodes = [
            {
                "data": {
                    "id": e.id,
                    "label": e.name,
                    "type": e.type.value,
                    "confidence": e.confidence,
                },
                "style": {
                    "background-color": _get_color_for_type(e.type),
                },
            }
            for e in entities
        ]
        
        edges = [
            {
                "data": {
                    "source": r.source_id,
                    "target": r.target_id,
                    "label": r.type.value,
                    "confidence": r.confidence,
                },
                "style": {
                    "line-style": "solid" if not r.is_inferred else "dashed",
                },
            }
            for r in relations
        ]
        
        return {"nodes": nodes, "edges": edges}
    
    except Exception as e:
        logger.error(f"Error generating visualization data: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        )


def _get_color_for_type(entity_type: EntityType) -> str:
    """Get color for entity type."""
    color_map = {
        EntityType.PERSON: "#3498db",
        EntityType.ORGANIZATION: "#e74c3c",
        EntityType.PROJECT: "#2ecc71",
        EntityType.FILE: "#f39c12",
        EntityType.CONCEPT: "#9b59b6",
        EntityType.TECHNOLOGY: "#1abc9c",
        EntityType.TASK: "#34495e",
        EntityType.EVENT: "#e67e22",
    }
    return color_map.get(entity_type, "#95a5a6")


# ============================================================================
# Static Files and Visualization UI
# ============================================================================

# Mount static files for visualization
if VISUALIZATION_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(VISUALIZATION_DIR)), name="static")
    logger.info(f"Mounted visualization static files from {VISUALIZATION_DIR}")
else:
    logger.warning(f"Visualization directory not found: {VISUALIZATION_DIR}")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - redirect to visualization."""
    return {
        "name": "AIOS Knowledge Graph API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "visualization": "/visualization",
            "api": "/api/v1"
        }
    }


@app.get("/visualization", tags=["Visualization"])
async def visualization_ui():
    """Serve visualization UI."""
    index_file = VISUALIZATION_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    else:
        raise HTTPException(
            status_code=404,
            detail="Visualization UI not found"
        )
