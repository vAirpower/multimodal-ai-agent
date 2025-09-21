"""
Custom middleware for FastAPI application
"""

import os
import time
import uuid
import logging
from typing import Dict, Optional
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import Request, Response, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from jose import jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to add unique request ID to each request"""
    
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all requests and responses"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(
            f"Request: {request.method} {request.url.path} "
            f"[Request ID: {getattr(request.state, 'request_id', 'N/A')}]"
        )
        
        response = await call_next(request)
        
        # Calculate process time
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        # Log response
        logger.info(
            f"Response: {response.status_code} "
            f"[Request ID: {getattr(request.state, 'request_id', 'N/A')}] "
            f"[Process Time: {process_time:.3f}s]"
        )
        
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting"""
    
    def __init__(self, app: ASGIApp, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients: Dict[str, list] = defaultdict(list)
    
    async def dispatch(self, request: Request, call_next):
        # Get client identifier (IP address or user ID)
        client_id = request.client.host if request.client else "unknown"
        
        # Get current time
        now = datetime.now()
        
        # Clean old entries
        self.clients[client_id] = [
            timestamp for timestamp in self.clients[client_id]
            if timestamp > now - timedelta(seconds=self.period)
        ]
        
        # Check rate limit
        if len(self.clients[client_id]) >= self.calls:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Maximum {self.calls} calls per {self.period} seconds."
            )
        
        # Add current request
        self.clients[client_id].append(now)
        
        response = await call_next(request)
        return response


class AuthenticationMiddleware(BaseHTTPMiddleware):
    """Middleware for JWT authentication"""
    
    # Paths that don't require authentication
    EXEMPT_PATHS = [
        "/",
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/v1/auth/login",
        "/api/v1/auth/register",
        "/api/v1/auth/refresh"
    ]
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.secret_key = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
        self.algorithm = "HS256"
        self.bearer = HTTPBearer(auto_error=False)
    
    async def dispatch(self, request: Request, call_next):
        # Check if path is exempt
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)
        
        # Check for WebSocket connections (they handle auth differently)
        if request.url.path.startswith("/ws"):
            return await call_next(request)
        
        # Get authorization header
        authorization = request.headers.get("Authorization")
        
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=401,
                detail="Missing or invalid authorization header"
            )
        
        # Extract token
        token = authorization.replace("Bearer ", "")
        
        try:
            # Decode JWT token
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            
            # Add user info to request state
            request.state.user_id = payload.get("user_id")
            request.state.username = payload.get("username")
            request.state.roles = payload.get("roles", [])
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )
        
        response = await call_next(request)
        return response


class SessionMiddleware(BaseHTTPMiddleware):
    """Middleware for session management"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.sessions: Dict[str, dict] = {}
        self.session_timeout = int(os.getenv("SESSION_TIMEOUT", "3600"))  # 1 hour default
    
    async def dispatch(self, request: Request, call_next):
        # Get session ID from header or cookie
        session_id = request.headers.get("X-Session-ID")
        if not session_id:
            session_id = request.cookies.get("session_id")
        
        # Get or create session
        if session_id and session_id in self.sessions:
            session = self.sessions[session_id]
            
            # Check if session is expired
            if datetime.now() - session["last_active"] > timedelta(seconds=self.session_timeout):
                del self.sessions[session_id]
                session = None
            else:
                # Update last active time
                session["last_active"] = datetime.now()
        else:
            # Create new session
            session_id = str(uuid.uuid4())
            session = {
                "id": session_id,
                "created_at": datetime.now(),
                "last_active": datetime.now(),
                "data": {}
            }
            self.sessions[session_id] = session
        
        # Add session to request state
        if session:
            request.state.session = session
            request.state.session_id = session_id
        
        response = await call_next(request)
        
        # Set session cookie
        if session:
            response.set_cookie(
                key="session_id",
                value=session_id,
                max_age=self.session_timeout,
                httponly=True,
                secure=os.getenv("USE_HTTPS", "false").lower() == "true",
                samesite="lax"
            )
        
        return response


# Password hashing utility
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthUtils:
    """Authentication utility functions"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(
        data: dict,
        secret_key: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(hours=24)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode,
            secret_key,
            algorithm="HS256"
        )
        
        return encoded_jwt
    
    @staticmethod
    def decode_token(token: str, secret_key: str) -> dict:
        """Decode a JWT token"""
        try:
            payload = jwt.decode(
                token,
                secret_key,
                algorithms=["HS256"]
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )


# Export middleware classes
__all__ = [
    'RequestIDMiddleware',
    'LoggingMiddleware',
    'RateLimitMiddleware',
    'AuthenticationMiddleware',
    'SessionMiddleware',
    'AuthUtils'
]
