from functools import wraps
from flask import request, jsonify
from services.user_service import UserService
import jwt
import os

def require_auth(f):
    """Decorator to require valid authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization")
        
        if auth_header:
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({"error": "Invalid token format"}), 401
        
        if not token:
            return jsonify({"error": "Token required"}), 401
        
        try:
            # Store token in kwargs for access in the route
            kwargs['token'] = token
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": str(e)}), 401
    
    return decorated_function


def require_role(required_role):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            uid = request.headers.get("X-User-ID")
            
            if not uid:
                return jsonify({"error": "User ID required"}), 401
            
            user_role = UserService.get_user_role(uid)
            
            if not user_role:
                return jsonify({"error": "User not found"}), 404
            
            # Role hierarchy: admin > doctor > user
            role_hierarchy = {"user": 1, "doctor": 2, "admin": 3}
            
            if role_hierarchy.get(user_role, 0) < role_hierarchy.get(required_role, 0):
                return jsonify({"error": f"Requires {required_role} role"}), 403
            
            kwargs['uid'] = uid
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def require_permission(permission):
    """Decorator to require specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            uid = request.headers.get("X-User-ID")
            
            if not uid:
                return jsonify({"error": "User ID required"}), 401
            
            if not UserService.has_permission(uid, permission):
                return jsonify({"error": f"Permission '{permission}' required"}), 403
            
            kwargs['uid'] = uid
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_current_user():
    """Get current user from request headers"""
    uid = request.headers.get("X-User-ID")
    if uid:
        return UserService.get_user_profile(uid)
    return None
