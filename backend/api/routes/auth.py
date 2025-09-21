"""
Authentication API routes
"""

import os
import logging
from datetime import timedelta
from fastapi import APIRouter, HTTPException

from api.models import AuthRequest, AuthResponse
from api.middleware import AuthUtils

logger = logging.getLogger(__name__)
router = APIRouter()

# Simple in-memory user store (for demo purposes) - using email as key
USERS = {
    "admin@example.com": AuthUtils.hash_password("admin123"),
    "user@example.com": AuthUtils.hash_password("user123"),
    "test@example.com": AuthUtils.hash_password("testpass123")  # Add test user from frontend
}


@router.post("/login", response_model=AuthResponse)
async def login(request: AuthRequest):
    """Login endpoint"""
    try:
        # Verify credentials using email
        if request.email not in USERS:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        if not AuthUtils.verify_password(request.password, USERS[request.email]):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create access token
        token_data = {
            "user_id": request.email,
            "email": request.email
        }
        
        access_token = AuthUtils.create_access_token(
            data=token_data,
            secret_key=os.getenv("JWT_SECRET", "your-secret-key-change-in-production"),
            expires_delta=timedelta(hours=24)
        )
        
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=86400  # 24 hours
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Authentication failed")


@router.post("/register")
async def register(request: AuthRequest):
    """Register new user (simplified)"""
    if request.email in USERS:
        raise HTTPException(status_code=400, detail="User already exists")
    
    USERS[request.email] = AuthUtils.hash_password(request.password)
    return {"status": "success", "message": "User registered"}


@router.get("/me")
async def get_current_user():
    """Get current user information"""
    # For now, return a simple user object
    # TODO: Integrate with PostgreSQL for real user data
    return {
        "user_id": "test@example.com",
        "email": "test@example.com", 
        "created_at": "2025-01-01T00:00:00Z",
        "is_active": True
    }


@router.post("/refresh")
async def refresh_token():
    """Refresh token endpoint (placeholder)"""
    return {"message": "Token refresh not implemented"}
