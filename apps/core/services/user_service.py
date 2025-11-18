"""
Business logic for User operations.
Services contain all business rules and coordinate between repositories.
"""
from typing import Optional, Dict, Any, List
from django.core.paginator import Paginator
from apps.core.repositories.user_repository import UserRepository
from apps.core.models.user import User
from apps.core.utils.exceptions import (
    BadRequestError,
    NotFoundError,
    ConflictError
)


class UserService:
    """Service layer for User business logic."""
    
    def __init__(self):
        self.repository = UserRepository()
    
    def get_all_users(self, page: int = 1, page_size: int = 20, filters: Optional[dict] = None) -> Dict[str, Any]:
        """
        Get paginated list of users.
        
        Args:
            page: Page number
            page_size: Number of items per page
            filters: Optional filters
            
        Returns:
            Dictionary containing paginated users and metadata
        """
        queryset = self.repository.get_all(filters)
        paginator = Paginator(queryset, page_size)
        
        page_obj = paginator.get_page(page)
        
        return {
            'users': list(page_obj.object_list),
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'total_items': paginator.count,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous()
            }
        }
    
    def get_user_by_id(self, user_id: int) -> User:
        """
        Get user by ID.
        
        Args:
            user_id: The user's ID
            
        Returns:
            User object
            
        Raises:
            NotFoundError: If user not found
        """
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User with ID {user_id} not found")
        return user
    
    def create_user(self, user_data: dict) -> User:
        """
        Create a new user.
        
        Args:
            user_data: Dictionary containing user data
            
        Returns:
            Created User object
            
        Raises:
            ConflictError: If email already exists
        """
        # Check if email already exists
        if self.repository.exists_by_email(user_data['email']):
            raise ConflictError(f"Email {user_data['email']} already exists")
        
        # Extract password and hash it
        password = user_data.pop('password')
        
        # Create user
        user = self.repository.create(user_data)
        
        # Set hashed password
        user.set_password(password)
        user.save()
        
        return user
    
    def update_user(self, user_id: int, update_data: dict) -> User:
        """
        Update an existing user.
        
        Args:
            user_id: The user's ID
            update_data: Dictionary containing fields to update
            
        Returns:
            Updated User object
            
        Raises:
            NotFoundError: If user not found
            ConflictError: If email already exists for another user
        """
        user = self.get_user_by_id(user_id)
        
        # Check if email is being updated and if it already exists
        if 'email' in update_data and update_data['email'] != user.email:
            if self.repository.exists_by_email(update_data['email']):
                raise ConflictError(f"Email {update_data['email']} already exists")
        
        # Update user
        updated_user = self.repository.update(user, update_data)
        return updated_user
    
    def delete_user(self, user_id: int) -> None:
        """
        Delete a user.
        
        Args:
            user_id: The user's ID
            
        Raises:
            NotFoundError: If user not found
        """
        user = self.get_user_by_id(user_id)
        self.repository.delete(user)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            email: The user's email
            
        Returns:
            User object or None
        """
        return self.repository.get_by_email(email)

