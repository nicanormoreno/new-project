"""
Pydantic validators for User model (Python's equivalent to Zod).
These schemas validate all incoming request data.
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
import re


class UserCreateSchema(BaseModel):
    """Schema for user registration."""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, max_length=128, description="User's password")
    first_name: str = Field(..., min_length=1, max_length=100, description="User's first name")
    last_name: str = Field(..., min_length=1, max_length=100, description="User's last name")
    
    @validator('password')
    def validate_password(cls, v):
        """
        Validate password strength (OWASP recommendations):
        - At least 8 characters
        - Contains uppercase and lowercase
        - Contains numbers
        - Contains special characters
        """
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
    
    @validator('first_name', 'last_name')
    def validate_name(cls, v):
        """Sanitize names to prevent XSS."""
        if not v.replace(' ', '').isalpha():
            raise ValueError('Name must contain only letters and spaces')
        return v.strip()
    
    class Config:
        str_strip_whitespace = True


class UserUpdateSchema(BaseModel):
    """Schema for updating user information."""
    email: Optional[EmailStr] = None
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = None
    
    @validator('first_name', 'last_name')
    def validate_name(cls, v):
        """Sanitize names to prevent XSS."""
        if v is not None and not v.replace(' ', '').isalpha():
            raise ValueError('Name must contain only letters and spaces')
        return v.strip() if v else v
    
    class Config:
        str_strip_whitespace = True


class UserLoginSchema(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=1, description="User's password")
    
    class Config:
        str_strip_whitespace = True


class UserResponseSchema(BaseModel):
    """Schema for user response (excludes sensitive data)."""
    id: int
    email: str
    first_name: str
    last_name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True  # Allows Pydantic to work with ORM objects


class PaginationQuerySchema(BaseModel):
    """Schema for pagination query parameters."""
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    
    class Config:
        str_strip_whitespace = True

