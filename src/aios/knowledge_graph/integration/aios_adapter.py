"""AIOS Knowledge Graph Adapter for seamless integration."""

from typing import List, Dict, Any, Optional
import logging

from ..core.manager import KnowledgeGraphManager
from ..core.models import Entity, Relation, EntityType, RelationType

logger = logging.getLogger(__name__)


class AIOSKnowledgeGraphAdapter:
    """
    Adapter for integrating Knowledge Graph with AIOS systems.
    
    This adapter provides hooks and utilities for:
    - Automatic knowledge extraction from sessions
    - Skill usage tracking
    - Task execution tracking
    - Context enhancement
    - Intelligent recommendations
    """
    
    def __init__(
        self,
        kg_manager: Optional[KnowledgeGraphManager] = None,
        auto_extract: bool = True,
        enable_recommendations: bool = True,
    ):
        """
        Initialize the AIOS adapter.
        
        Args:
            kg_manager: Knowledge graph manager instance (creates new if None)
            auto_extract: Enable automatic knowledge extraction
            enable_recommendations: Enable intelligent recommendations
        """
        self.kg_manager = kg_manager or KnowledgeGraphManager(enable_extraction=True)
        self.auto_extract = auto_extract
        self.enable_recommendations = enable_recommendations
        
        logger.info("AIOS Knowledge Graph Adapter initialized")
    
    # Session hooks
    def on_session_message(
        self,
        session_id: str,
        user_message: str,
        assistant_response: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Hook called when a session message is processed.
        
        Extracts knowledge from the conversation and adds to graph.
        
        Args:
            session_id: Session identifier
            user_message: User's message
            assistant_response: Assistant's response
            metadata: Additional metadata
        """
        if not self.auto_extract:
            return
        
        try:
            # Extract knowledge from both messages
            combined_text = f"{user_message}\n{assistant_response}"
            entities, relations = self.kg_manager.extract_from_text(combined_text)
            
            # Add session entity if not exists
            session_entity_id = f"session_{session_id}"
            session_entity = self.kg_manager.get_entity(session_entity_id)
            
            if session_entity is None:
                session_entity = Entity(
                    id=session_entity_id,
                    type=EntityType.EVENT,
                    name=f"Session {session_id}",
                    attributes={"type": "conversation", "session_id": session_id},
                    confidence=1.0,
                )
                self.kg_manager.add_entity(session_entity)
            
            # Link extracted entities to session
            for entity in entities:
                try:
                    relation = Relation(
                        id=Relation.generate_id(),
                        source_id=entity.id,
                        target_id=session_entity_id,
                        type=RelationType.RELATED_TO,
                        attributes={"context": "mentioned_in_session"},
                        confidence=0.7,
                        is_inferred=False,
                    )
                    self.kg_manager.add_relation(relation)
                except Exception as e:
                    logger.debug(f"Failed to link entity to session: {e}")
            
            logger.info(f"Extracted {len(entities)} entities and {len(relations)} relations from session {session_id}")
        
        except Exception as e:
            logger.error(f"Error extracting knowledge from session: {e}")
    
    # Skill hooks
    def on_skill_used(
        self,
        skill_name: str,
        skill_description: str,
        user_id: Optional[str] = None,
        success: bool = True,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Hook called when a skill is used.
        
        Tracks skill usage and relationships.
        
        Args:
            skill_name: Name of the skill
            skill_description: Description of the skill
            user_id: User identifier (optional)
            success: Whether skill execution was successful
            metadata: Additional metadata
        """
        try:
            # Create or get skill entity
            skill_entity_id = f"skill_{skill_name.lower().replace(' ', '_')}"
            skill_entity = self.kg_manager.get_entity(skill_entity_id)
            
            if skill_entity is None:
                skill_entity = Entity(
                    id=skill_entity_id,
                    type=EntityType.TECHNOLOGY,
                    name=skill_name,
                    attributes={
                        "description": skill_description,
                        "type": "skill",
                        "usage_count": 1,
                        "success_count": 1 if success else 0,
                    },
                    confidence=1.0,
                )
                self.kg_manager.add_entity(skill_entity)
            else:
                # Update usage statistics
                usage_count = skill_entity.attributes.get("usage_count", 0) + 1
                success_count = skill_entity.attributes.get("success_count", 0) + (1 if success else 0)
                
                self.kg_manager.update_entity(skill_entity_id, {
                    "attributes": {
                        **skill_entity.attributes,
                        "usage_count": usage_count,
                        "success_count": success_count,
                    }
                })
            
            # Link user to skill if user_id provided
            if user_id:
                user_entity_id = f"user_{user_id}"
                user_entity = self.kg_manager.get_entity(user_entity_id)
                
                if user_entity is None:
                    user_entity = Entity(
                        id=user_entity_id,
                        type=EntityType.PERSON,
                        name=f"User {user_id}",
                        attributes={"user_id": user_id},
                        confidence=1.0,
                    )
                    self.kg_manager.add_entity(user_entity)
                
                # Create USES relation
                relation = Relation(
                    id=Relation.generate_id(),
                    source_id=user_entity_id,
                    target_id=skill_entity_id,
                    type=RelationType.USES,
                    attributes={"success": success},
                    confidence=1.0,
                    is_inferred=False,
                )
                self.kg_manager.add_relation(relation)
            
            logger.info(f"Tracked skill usage: {skill_name}")
        
        except Exception as e:
            logger.error(f"Error tracking skill usage: {e}")
    
    # Task hooks
    def on_task_completed(
        self,
        task_name: str,
        task_description: str,
        project_name: Optional[str] = None,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Hook called when a task is completed.
        
        Tracks task execution and relationships.
        
        Args:
            task_name: Name of the task
            task_description: Description of the task
            project_name: Associated project name (optional)
            user_id: User identifier (optional)
            metadata: Additional metadata
        """
        try:
            # Create task entity
            task_entity_id = f"task_{task_name.lower().replace(' ', '_')}"
            task_entity = Entity(
                id=task_entity_id,
                type=EntityType.TASK,
                name=task_name,
                attributes={
                    "description": task_description,
                    "status": "completed",
                    **(metadata or {}),
                },
                confidence=1.0,
            )
            self.kg_manager.add_entity(task_entity)
            
            # Link to project if provided
            if project_name:
                project_entity_id = f"project_{project_name.lower().replace(' ', '_')}"
                project_entity = self.kg_manager.get_entity(project_entity_id)
                
                if project_entity is None:
                    project_entity = Entity(
                        id=project_entity_id,
                        type=EntityType.PROJECT,
                        name=project_name,
                        attributes={},
                        confidence=1.0,
                    )
                    self.kg_manager.add_entity(project_entity)
                
                # Create BELONGS_TO relation
                relation = Relation(
                    id=Relation.generate_id(),
                    source_id=task_entity_id,
                    target_id=project_entity_id,
                    type=RelationType.BELONGS_TO,
                    confidence=1.0,
                    is_inferred=False,
                )
                self.kg_manager.add_relation(relation)
            
            # Link to user if provided
            if user_id:
                user_entity_id = f"user_{user_id}"
                user_entity = self.kg_manager.get_entity(user_entity_id)
                
                if user_entity is None:
                    user_entity = Entity(
                        id=user_entity_id,
                        type=EntityType.PERSON,
                        name=f"User {user_id}",
                        attributes={"user_id": user_id},
                        confidence=1.0,
                    )
                    self.kg_manager.add_entity(user_entity)
                
                # Create CREATED_BY relation
                relation = Relation(
                    id=Relation.generate_id(),
                    source_id=task_entity_id,
                    target_id=user_entity_id,
                    type=RelationType.CREATED_BY,
                    confidence=1.0,
                    is_inferred=False,
                )
                self.kg_manager.add_relation(relation)
            
            logger.info(f"Tracked task completion: {task_name}")
        
        except Exception as e:
            logger.error(f"Error tracking task completion: {e}")
    
    # Context enhancement
    def get_context_for_query(
        self,
        query: str,
        max_entities: int = 10,
    ) -> Dict[str, Any]:
        """
        Get relevant context from knowledge graph for a query.
        
        Args:
            query: User query
            max_entities: Maximum number of entities to return
            
        Returns:
            Dictionary with relevant context
        """
        if not self.kg_manager.enable_extraction:
            return {"entities": [], "relations": []}
        
        try:
            # Extract entities from query
            entities, _ = self.kg_manager.extract_from_text(query)
            
            # Get related entities from graph
            related_entities = []
            for entity in entities[:max_entities]:
                neighbors = self.kg_manager.get_neighbors(entity.id)
                related_entities.extend(neighbors)
            
            # Remove duplicates
            unique_entities = {e.id: e for e in related_entities}
            
            return {
                "query_entities": [e.to_dict() for e in entities],
                "related_entities": [e.to_dict() for e in unique_entities.values()],
            }
        
        except Exception as e:
            logger.error(f"Error getting context for query: {e}")
            return {"entities": [], "relations": []}
    
    # Recommendations
    def recommend_skills(
        self,
        user_id: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Recommend skills for a user based on graph analysis.
        
        Args:
            user_id: User identifier
            top_k: Number of recommendations to return
            
        Returns:
            List of recommended skills
        """
        if not self.enable_recommendations:
            return []
        
        try:
            user_entity_id = f"user_{user_id}"
            user_entity = self.kg_manager.get_entity(user_entity_id)
            
            if user_entity is None:
                return []
            
            # Get skills used by user
            used_skills = self.kg_manager.get_neighbors(
                user_entity_id,
                relation_type=RelationType.USES
            )
            used_skill_ids = {s.id for s in used_skills}
            
            # Get all skills
            all_skills = self.kg_manager.get_entities_by_type(EntityType.TECHNOLOGY)
            skill_entities = [s for s in all_skills if s.attributes.get("type") == "skill"]
            
            # Filter out already used skills
            unused_skills = [s for s in skill_entities if s.id not in used_skill_ids]
            
            # Sort by usage count (popularity)
            sorted_skills = sorted(
                unused_skills,
                key=lambda s: s.attributes.get("usage_count", 0),
                reverse=True
            )
            
            return [s.to_dict() for s in sorted_skills[:top_k]]
        
        except Exception as e:
            logger.error(f"Error recommending skills: {e}")
            return []
    
    def recommend_related_entities(
        self,
        entity_id: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Recommend related entities based on graph structure.
        
        Args:
            entity_id: Source entity ID
            top_k: Number of recommendations to return
            
        Returns:
            List of recommended entities
        """
        if not self.enable_recommendations:
            return []
        
        try:
            # Get direct neighbors
            neighbors = self.kg_manager.get_neighbors(entity_id)
            
            # Get second-degree neighbors
            second_degree = []
            for neighbor in neighbors:
                second_degree.extend(self.kg_manager.get_neighbors(neighbor.id))
            
            # Remove duplicates and source entity
            unique_entities = {e.id: e for e in second_degree if e.id != entity_id}
            
            # Remove direct neighbors from recommendations
            neighbor_ids = {n.id for n in neighbors}
            recommendations = [e for e in unique_entities.values() if e.id not in neighbor_ids]
            
            return [e.to_dict() for e in recommendations[:top_k]]
        
        except Exception as e:
            logger.error(f"Error recommending related entities: {e}")
            return []
    
    # Initialization
    def initialize_on_startup(self) -> None:
        """Initialize the adapter when AIOS starts."""
        logger.info("Knowledge Graph adapter initialized on AIOS startup")
        
        # Load existing graph if available
        try:
            self.kg_manager.load()
            logger.info("Loaded existing knowledge graph")
        except Exception as e:
            logger.debug(f"No existing graph to load: {e}")
    
    def shutdown(self) -> None:
        """Clean up resources when AIOS shuts down."""
        try:
            self.kg_manager.save()
            logger.info("Saved knowledge graph on shutdown")
        except Exception as e:
            logger.error(f"Error saving graph on shutdown: {e}")
