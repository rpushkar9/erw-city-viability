"""Database configuration for ERW Platform

Centralized database instance to be shared across all models.
"""

from flask_sqlalchemy import SQLAlchemy

# Create database instance
db = SQLAlchemy()

def init_db(app):
    """Initialize database with Flask app."""
    db.init_app(app)

    # Import all models to ensure they're registered
    from models.city import City
    from models.agricultural_region import AgriculturalRegion
    from models.quarry import Quarry
    from models.transport_route import TransportRoute
    from models.erw_score import ERWScore

    return db