"""
Authentication business logic.
Handles user authentication and JWT token generation.
"""
from typing import Dict, Any
from rest_framework_simplejwt.tokens import RefreshToken
from apps.core.repositories.user_repository import UserRepository
from apps.core.models.user import User
from apps.core.utils.exceptions import UnauthorizedError


class AuthService:
    """Service layer for authentication logic."""
    
    def __init__(self):
        self.repository = UserRepository()
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate user and generate JWT tokens.
        
        Args:
            email: User's email
            password: User's password
            
        Returns:
            Dictionary containing user data and tokens
            
        Raises:
            UnauthorizedError: If credentials are invalid
        """
        # Get user by email
        user = self.repository.get_by_email(email)
        
        if not user:
            raise UnauthorizedError("Invalid email or password")
        
        # Check if user is active
        if not user.is_active:
            raise UnauthorizedError("User account is inactive")
        
        # Verify password
        if not user.check_password(password):
            raise UnauthorizedError("Invalid email or password")
        
        # Generate JWT tokens
        tokens = self._generate_tokens(user)
        
        return {
            'user': user,
            'access_token': tokens['access'],
            'refresh_token': tokens['refresh']
        }
    
    def refresh_token(self, refresh_token: str) -> Dict[str, str]:
        """
        Generate new access token from refresh token.
        
        Args:
            refresh_token: The refresh token
            
        Returns:
            Dictionary containing new access token
            
        Raises:
            UnauthorizedError: If refresh token is invalid
        """
        try:
            token = RefreshToken(refresh_token)
            return {
                'access_token': str(token.access_token)
            }
        except Exception:
            raise UnauthorizedError("Invalid or expired refresh token")
    
    def _generate_tokens(self, user: User) -> Dict[str, str]:
        """
        Generate JWT access and refresh tokens for user.
        
        Args:
            user: User object
            
        Returns:
            Dictionary containing access and refresh tokens
        """
        refresh = RefreshToken.for_user(user)
        
        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }

