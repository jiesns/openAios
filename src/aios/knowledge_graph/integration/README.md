# AIOS Knowledge Graph Integration

Integration adapter for seamlessly connecting the Knowledge Graph system with AIOS core components.

## Overview

The AIOS Knowledge Graph Adapter provides automatic knowledge extraction and tracking for:
- Session conversations
- Skill usage
- Task execution
- Context enhancement
- Intelligent recommendations

## Quick Start

```python
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

# Initialize adapter
adapter = AIOSKnowledgeGraphAdapter(
    auto_extract=True,
    enable_recommendations=True
)

# Initialize on AIOS startup
adapter.initialize_on_startup()
```

## Features

### 1. Session Message Tracking

Automatically extract knowledge from conversations:

```python
# Hook into session message handler
adapter.on_session_message(
    session_id="session_123",
    user_message="I'm working on the AIOS project",
    assistant_response="Great! The AIOS project is an AI operating system.",
    metadata={"timestamp": "2024-01-01T00:00:00"}
)
```

**What it does:**
- Extracts entities and relations from messages
- Creates session entity
- Links extracted knowledge to session
- Builds conversation history graph

### 2. Skill Usage Tracking

Track which skills are used and by whom:

```python
# Hook into skill execution
adapter.on_skill_used(
    skill_name="Code Generator",
    skill_description="Generates code based on requirements",
    user_id="user_123",
    success=True,
    metadata={"execution_time": 1.5}
)
```

**What it does:**
- Creates/updates skill entity
- Tracks usage statistics
- Links users to skills they use
- Records success/failure rates

### 3. Task Completion Tracking

Track task execution and project relationships:

```python
# Hook into task completion
adapter.on_task_completed(
    task_name="Implement REST API",
    task_description="Create FastAPI endpoints for knowledge graph",
    project_name="Knowledge Graph System",
    user_id="user_123",
    metadata={"duration": "2 hours"}
)
```

**What it does:**
- Creates task entity
- Links task to project
- Links task to user (creator)
- Builds project structure graph

### 4. Context Enhancement

Get relevant context for user queries:

```python
# Get context for a query
context = adapter.get_context_for_query(
    query="How do I use the knowledge graph API?",
    max_entities=10
)

print(context["query_entities"])    # Entities mentioned in query
print(context["related_entities"])  # Related entities from graph
```

**Use cases:**
- Enhance LLM prompts with relevant context
- Provide related information to users
- Improve search results

### 5. Intelligent Recommendations

#### Skill Recommendations

Recommend skills to users based on usage patterns:

```python
# Recommend skills for a user
recommendations = adapter.recommend_skills(
    user_id="user_123",
    top_k=5
)

for skill in recommendations:
    print(f"- {skill['name']}: {skill['attributes']['description']}")
```

#### Related Entity Recommendations

Find related entities based on graph structure:

```python
# Recommend related entities
related = adapter.recommend_related_entities(
    entity_id="project_aios",
    top_k=5
)

for entity in related:
    print(f"- {entity['name']} ({entity['type']})")
```

## Integration with AIOS Components

### Session System Integration

```python
class AIOSSession:
    def __init__(self):
        self.kg_adapter = AIOSKnowledgeGraphAdapter()
    
    def process_message(self, user_message: str) -> str:
        # Process message
        assistant_response = self.generate_response(user_message)
        
        # Track in knowledge graph
        self.kg_adapter.on_session_message(
            session_id=self.session_id,
            user_message=user_message,
            assistant_response=assistant_response
        )
        
        return assistant_response
    
    def generate_response(self, message: str) -> str:
        # Get relevant context from knowledge graph
        context = self.kg_adapter.get_context_for_query(message)
        
        # Enhance prompt with context
        enhanced_prompt = f"""
        Context from knowledge graph:
        {context}
        
        User message: {message}
        """
        
        # Generate response with enhanced context
        return self.llm.generate(enhanced_prompt)
```

### Skill System Integration

```python
class SkillExecutor:
    def __init__(self):
        self.kg_adapter = AIOSKnowledgeGraphAdapter()
    
    def execute_skill(self, skill_name: str, user_id: str, **kwargs):
        try:
            # Execute skill
            result = self.run_skill(skill_name, **kwargs)
            
            # Track successful execution
            self.kg_adapter.on_skill_used(
                skill_name=skill_name,
                skill_description=self.get_skill_description(skill_name),
                user_id=user_id,
                success=True
            )
            
            return result
        
        except Exception as e:
            # Track failed execution
            self.kg_adapter.on_skill_used(
                skill_name=skill_name,
                skill_description=self.get_skill_description(skill_name),
                user_id=user_id,
                success=False
            )
            raise
```

### Task System Integration

```python
class TaskManager:
    def __init__(self):
        self.kg_adapter = AIOSKnowledgeGraphAdapter()
    
    def complete_task(self, task: Task, user_id: str):
        # Mark task as complete
        task.status = "completed"
        
        # Track in knowledge graph
        self.kg_adapter.on_task_completed(
            task_name=task.name,
            task_description=task.description,
            project_name=task.project,
            user_id=user_id,
            metadata={
                "duration": task.duration,
                "priority": task.priority
            }
        )
```

## Configuration

### Environment Variables

```bash
# Knowledge graph storage path
export KG_PERSIST_PATH="/path/to/kg/storage"

# Enable/disable features
export KG_AUTO_EXTRACT=true
export KG_ENABLE_RECOMMENDATIONS=true
```

### Programmatic Configuration

```python
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

# Create custom knowledge graph manager
kg_manager = KnowledgeGraphManager(
    persist_path="/custom/path",
    auto_save=True,
    enable_extraction=True
)

# Create adapter with custom manager
adapter = AIOSKnowledgeGraphAdapter(
    kg_manager=kg_manager,
    auto_extract=True,
    enable_recommendations=True
)
```

## Lifecycle Management

### Startup

```python
def aios_startup():
    """Initialize AIOS and knowledge graph adapter."""
    adapter = AIOSKnowledgeGraphAdapter()
    adapter.initialize_on_startup()
    return adapter
```

### Shutdown

```python
def aios_shutdown(adapter: AIOSKnowledgeGraphAdapter):
    """Clean up resources on shutdown."""
    adapter.shutdown()
```

## Best Practices

### 1. Use Context Enhancement Wisely

Don't overload prompts with too much context:

```python
# Good: Limit context size
context = adapter.get_context_for_query(query, max_entities=5)

# Bad: Too much context
context = adapter.get_context_for_query(query, max_entities=100)
```

### 2. Handle Extraction Failures Gracefully

Knowledge extraction may fail for some inputs:

```python
try:
    adapter.on_session_message(...)
except Exception as e:
    logger.warning(f"Knowledge extraction failed: {e}")
    # Continue without extraction
```

### 3. Batch Operations for Performance

For bulk operations, consider batching:

```python
# Process multiple tasks
for task in tasks:
    adapter.on_task_completed(...)

# Save once at the end
adapter.kg_manager.save()
```

### 4. Monitor Graph Size

Keep track of graph size and clean up periodically:

```python
stats = adapter.kg_manager.get_stats()
if stats["entity_count"] > 100000:
    # Implement cleanup strategy
    pass
```

## Examples

### Complete AIOS Integration

```python
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

class AIOS:
    def __init__(self):
        self.kg_adapter = AIOSKnowledgeGraphAdapter()
        self.kg_adapter.initialize_on_startup()
    
    def process_user_request(self, user_id: str, message: str):
        # Get context
        context = self.kg_adapter.get_context_for_query(message)
        
        # Generate response
        response = self.generate_response(message, context)
        
        # Track conversation
        self.kg_adapter.on_session_message(
            session_id=self.current_session_id,
            user_message=message,
            assistant_response=response
        )
        
        return response
    
    def execute_skill(self, user_id: str, skill_name: str):
        # Execute skill
        result = self.skill_executor.execute(skill_name)
        
        # Track usage
        self.kg_adapter.on_skill_used(
            skill_name=skill_name,
            skill_description=self.get_skill_description(skill_name),
            user_id=user_id,
            success=True
        )
        
        return result
    
    def get_recommendations(self, user_id: str):
        # Get skill recommendations
        skills = self.kg_adapter.recommend_skills(user_id, top_k=5)
        
        return {
            "recommended_skills": skills
        }
    
    def shutdown(self):
        self.kg_adapter.shutdown()
```

## Troubleshooting

### Knowledge Extraction Not Working

Check if spaCy model is installed:

```bash
python -m spacy download en_core_web_sm
```

### Graph Not Persisting

Ensure write permissions:

```python
import os
persist_path = "/path/to/storage"
os.makedirs(persist_path, exist_ok=True)
```

### High Memory Usage

Limit graph size or implement cleanup:

```python
# Limit entities
stats = adapter.kg_manager.get_stats()
if stats["entity_count"] > 50000:
    # Implement cleanup
    pass
```

## Support

For issues and questions, please refer to the main Knowledge Graph documentation.
