"""
Security middleware for adding security headers.
Following OWASP Top 10 recommendations.
"""
import logging

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware:
    """
    Middleware to add security headers to all responses.
    Implements security best practices from OWASP.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # A05: Security Misconfiguration - Add security headers
        
        # Prevent clickjacking attacks
        response['X-Frame-Options'] = 'DENY'
        
        # Enable browser XSS protection
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Prevent MIME type sniffing
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Content Security Policy
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none';"
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy (formerly Feature Policy)
        response['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        
        return response

