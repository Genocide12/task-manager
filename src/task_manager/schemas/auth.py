"""
Authentication schemas for JWT and login/register
"""
from typing import Optional
from pydantic import BaseModel

class Token(BaseModel):
    """JWT Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds

class TokenData(BaseModel):
    """Token payload data schema"""
    user_id: Optional[int] = None
    username: Optional[str] = None
    email: Optional[str] = None
    is_superuser: bool = False
    
class RefreshToken(BaseModel):
    """Refresh token request schema"""
    refresh_token: str

class LoginResponse(BaseModel):
    """Login response with token and user data"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict  # UserResponse
    
class RegisterResponse(BaseModel):
    """Registration response"""
    message: str
    user: dict  # UserResponse
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int