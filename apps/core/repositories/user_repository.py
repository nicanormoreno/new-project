"""
Repository pattern for User model.
All database operations must go through repositories.
"""
from typing import Optional, List
from django.db.models import QuerySet
from apps.core.models.user import User


class UserRepository:
    """Repository for User database operations."""
    
    @staticmethod
    def get_all(filters: Optional[dict] = None) -> QuerySet[User]:
        """
        Get all users with optional filters.
        
        Args:
            filters: Dictionary of filter parameters
            
        Returns:
            QuerySet of User objects
        """
        queryset = User.objects.all()
        if filters:
            queryset = queryset.filter(**filters)
        return queryset
    
    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: The user's ID
            
        Returns:
            User object or None if not found
        """
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            email: The user's email
            
        Returns:
            User object or None if not found
        """
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            return None
    
    @staticmethod
    def create(user_data: dict) -> User:
        """
        Create a new user.
        
        Args:
            user_data: Dictionary containing user data
            
        Returns:
            Created User object
        """
        user = User(**user_data)
        user.save()
        return user
    
    @staticmethod
    def update(user: User, update_data: dict) -> User:
        """
        Update an existing user.
        
        Args:
            user: User object to update
            update_data: Dictionary containing fields to update
            
        Returns:
            Updated User object
        """
        for key, value in update_data.items():
            if value is not None:
                setattr(user, key, value)
        user.save()
        return user
    
    @staticmethod
    def delete(user: User) -> None:
        """
        Delete a user.
        
        Args:
            user: User object to delete
        """
        user.delete()
    
    @staticmethod
    def exists_by_email(email: str) -> bool:
        """
        Check if user exists by email.
        
        Args:
            email: The email to check
            
        Returns:
            True if user exists, False otherwise
        """
        return User.objects.filter(email=email).exists()
    
    @staticmethod
    def count(filters: Optional[dict] = None) -> int:
        """
        Count users with optional filters.
        
        Args:
            filters: Dictionary of filter parameters
            
        Returns:
            Count of users
        """
        queryset = User.objects.all()
        if filters:
            queryset = queryset.filter(**filters)
        return queryset.count()

