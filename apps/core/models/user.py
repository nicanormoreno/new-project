from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class User(models.Model):
    """User model following Django best practices with security considerations."""
    
    email = models.EmailField(unique=True, max_length=255, db_index=True)
    password = models.CharField(max_length=255)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return self.email
    
    def set_password(self, raw_password: str):
        """Hash and set the user's password."""
        self.password = make_password(raw_password)
    
    def check_password(self, raw_password: str) -> bool:
        """Check if the provided password matches the stored hash."""
        return check_password(raw_password, self.password)
    
    @property
    def full_name(self) -> str:
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}"

