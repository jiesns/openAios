"""Authentication and authorization for Knowledge Graph API."""

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from typing import Optional
import os

# API Key header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Get API key from environment variable
API_KEY = os.getenv("KG_API_KEY", "")


async def verify_api_key(api_key: Optional[str] = Security(api_key_header)) -> str:
    """
    Verify API key from request header.
    
    Args:
        api_key: API key from request header
        
    Returns:
        Verified API key
        
    Raises:
        HTTPException: If API key is invalid or missing
    """
    # If no API key is configured, allow all requests (development mode)
    if not API_KEY:
        return "development"
    
    # Check if API key is provided
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    # Verify API key
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    return api_key


# Role-based access control (simplified version)
class Permission:
    """Permission levels for API operations."""
    
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"


def check_permission(required_permission: str, api_key: str) -> bool:
    """
    Check if API key has required permission.
    
    Args:
        required_permission: Required permission level
        api_key: API key to check
        
    Returns:
        True if permission is granted
    """
    # In development mode, grant all permissions
    if api_key == "development":
        return True
    
    # In production, implement proper role-based access control
    # For now, all authenticated users have all permissions
    return True


async def require_permission(
    permission: str,
    api_key: str = Security(verify_api_key),
) -> str:
    """
    Dependency to require specific permission.
    
    Args:
        permission: Required permission level
        api_key: Verified API key
        
    Returns:
        API key if permission is granted
        
    Raises:
        HTTPException: If permission is denied
    """
    if not check_permission(permission, api_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission '{permission}' is required",
        )
    
    return api_key


# Helper functions for specific permissions
async def require_write_permission(api_key: str = Security(verify_api_key)) -> str:
    """Require write permission."""
    return await require_permission(Permission.WRITE, api_key)


async def require_read_permission(api_key: str = Security(verify_api_key)) -> str:
    """Require read permission."""
    return await require_permission(Permission.READ, api_key)


async def require_admin_permission(api_key: str = Security(verify_api_key)) -> str:
    """Require admin permission."""
    return await require_permission(Permission.ADMIN, api_key)
