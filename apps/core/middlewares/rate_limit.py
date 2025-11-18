"""
Rate limiting middleware.
Protects against brute force and DDoS attacks.
"""
import logging
from django.core.cache import cache
from django.http import JsonResponse
from apps.core.utils.exceptions import TooManyRequestsError

logger = logging.getLogger(__name__)


class RateLimitMiddleware:
    """
    Simple rate limiting middleware using Django cache.
    For production, consider using Redis or a dedicated rate limiting service.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Rate limits: requests per minute
        self.rate_limits = {
            '/api/v1/auth/login/': 10,  # 10 login attempts per minute (duplicado: 5 -> 10)
            'default': 120  # 120 requests per minute for other endpoints (duplicado: 60 -> 120)
        }
    
    def __call__(self, request):
        # Get client IP address
        ip_address = self._get_client_ip(request)
        
        # Get rate limit for this endpoint
        path = request.path
        rate_limit = self.rate_limits.get(path, self.rate_limits['default'])
        
        # Create cache key
        cache_key = f'rate_limit:{ip_address}:{path}'
        
        # Get current request count
        request_count = cache.get(cache_key, 0)
        
        # Check if rate limit exceeded
        if request_count >= rate_limit:
            logger.warning(f"Rate limit exceeded for IP {ip_address} on {path}")
            
            error = TooManyRequestsError("Too many requests. Please try again later.")
            return JsonResponse(
                error.to_dict(),
                status=error.status_code
            )
        
        # Increment request count
        cache.set(cache_key, request_count + 1, 60)  # 60 seconds TTL
        
        response = self.get_response(request)
        
        # Add rate limit headers
        response['X-RateLimit-Limit'] = str(rate_limit)
        response['X-RateLimit-Remaining'] = str(max(0, rate_limit - request_count - 1))
        
        return response
    
    def _get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

