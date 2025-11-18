"""
Request/Response logging middleware.
Implements security logging and monitoring (OWASP A09).
"""
import logging
import time
import json

logger = logging.getLogger('django.security')


class RequestLoggingMiddleware:
    """
    Middleware to log all API requests and responses.
    Useful for security monitoring and debugging.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Record start time
        start_time = time.time()
        
        # Log request
        self._log_request(request)
        
        # Process request
        response = self.get_response(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Log response
        self._log_response(request, response, duration)
        
        return response
    
    def _log_request(self, request):
        """Log incoming request."""
        log_data = {
            'method': request.method,
            'path': request.path,
            'user': str(request.user) if request.user.is_authenticated else 'anonymous',
            'ip': self._get_client_ip(request),
        }
        
        logger.info(f"Request: {json.dumps(log_data)}")
    
    def _log_response(self, request, response, duration):
        """Log outgoing response."""
        log_data = {
            'method': request.method,
            'path': request.path,
            'status': response.status_code,
            'duration_ms': round(duration * 1000, 2),
        }
        
        # Log as warning if error status code
        if response.status_code >= 400:
            logger.warning(f"Response: {json.dumps(log_data)}")
        else:
            logger.info(f"Response: {json.dumps(log_data)}")
    
    def _get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

