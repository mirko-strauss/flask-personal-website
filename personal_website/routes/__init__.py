# Re-export all blueprints so create_app() can import them from one place
from .home import home_bp
from .admin import admin_bp
from .auth import auth_bp
