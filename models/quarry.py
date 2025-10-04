"""Quarry Model for ERW Platform

Represents rock quarries that supply basalt and olivine for ERW programs.
Transport distance from quarries to agricultural regions is a key cost factor.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, Enum
from geoalchemy2 import Geometry
from datetime import datetime
import enum
from database import db

class RockType(enum.Enum):
    """Types of rock suitable for ERW."""
    BASALT = "basalt"
    OLIVINE = "olivine"
    DIABASE = "diabase"
    GABBRO = "gabbro"

class Quarry(db.Model):
    """Rock quarry model for ERW material sourcing.

    Quarries provide the crushed rock material essential for ERW programs.
    Distance from quarries to agricultural regions determines transport costs,
    which often dominate total ERW program expenses.
    """

    __tablename__ = 'quarries'

    # Primary identification
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    slug = Column(String(200), nullable=False, unique=True, index=True)

    # Location
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(Geometry('POINT', srid=4326))
    address = Column(Text)
    country = Column(String(100), nullable=False)
    region = Column(String(100))                       # State/province

    # Rock characteristics
    primary_rock_type = Column(Enum(RockType), nullable=False)
    secondary_rock_types = Column(String(200))         # Comma-separated additional types
    mg_content_percent = Column(Float)                 # Magnesium content (key for weathering)
    ca_content_percent = Column(Float)                 # Calcium content
    sio2_content_percent = Column(Float)               # Silica content

    # Production capacity
    annual_capacity_tons = Column(Integer)             # Maximum annual production
    current_utilization_percent = Column(Float)        # How much capacity is used
    available_capacity_tons = Column(Integer)          # Available for ERW programs

    # Processing capabilities
    can_crush_to_spec = Column(Boolean, default=False) # Can produce ERW-grade material
    crushing_cost_per_ton = Column(Float)              # USD per ton for crushing
    min_order_tons = Column(Integer)                   # Minimum order quantity

    # Economic factors
    base_price_per_ton = Column(Float)                 # USD per ton at quarry
    bulk_discount_available = Column(Boolean, default=False)
    bulk_discount_percent = Column(Float)              # Discount for large orders
    bulk_threshold_tons = Column(Integer)              # Minimum for bulk pricing

    # Logistics
    rail_access = Column(Boolean, default=False)       # Direct rail connection
    highway_access_quality = Column(Float)             # 0.0-1.0 road quality score
    loading_capacity_tons_per_day = Column(Integer)    # Daily loading capacity
    storage_capacity_tons = Column(Integer)            # On-site storage

    # Operational status
    is_active = Column(Boolean, default=True)
    environmental_permits = Column(Boolean, default=False)
    erw_partnership_interest = Column(Float)           # 0.0-1.0 willingness to supply ERW

    # Quality metrics
    consistency_score = Column(Float)                  # 0.0-1.0 product consistency
    reliability_score = Column(Float)                  # 0.0-1.0 delivery reliability
    sustainability_score = Column(Float)              # 0.0-1.0 environmental practices

    # Administrative
    contact_info = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Quarry {self.name} ({self.primary_rock_type.value})>'

    def __str__(self):
        return f'{self.name} - {self.primary_rock_type.value.title()} Quarry'

    @property
    def coordinates(self):
        """Return (latitude, longitude) tuple."""
        return (self.latitude, self.longitude)

    @property
    def effective_price_per_ton(self):
        """Calculate effective price including bulk discounts."""
        base_price = self.base_price_per_ton or 0

        if self.bulk_discount_available and self.bulk_discount_percent:
            return base_price * (1 - self.bulk_discount_percent / 100)

        return base_price

    @property
    def total_processing_cost_per_ton(self):
        """Total cost including crushing and base price."""
        base_cost = self.effective_price_per_ton
        crushing_cost = self.crushing_cost_per_ton or 0
        return base_cost + crushing_cost

    def calculate_transport_cost_to_point(self, target_lat, target_lon, cost_per_km_per_ton=0.18):
        """Calculate transport cost to a specific location.

        Args:
            target_lat: Target latitude
            target_lon: Target longitude
            cost_per_km_per_ton: Transport cost rate (USD per km per ton)

        Returns:
            Transport cost per ton in USD
        """
        # Simple distance calculation (could be enhanced with actual routing)
        import math

        lat1, lon1 = math.radians(self.latitude), math.radians(self.longitude)
        lat2, lon2 = math.radians(target_lat), math.radians(target_lon)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))

        # Earth radius in km
        distance_km = 6371 * c

        return distance_km * cost_per_km_per_ton

    def estimate_delivery_time_days(self, distance_km, tons_requested):
        """Estimate delivery timeline based on capacity and distance.

        Args:
            distance_km: Distance to delivery location
            tons_requested: Amount of material requested

        Returns:
            Estimated delivery time in days
        """
        # Base processing time
        daily_loading = self.loading_capacity_tons_per_day or 1000
        loading_days = max(1, tons_requested / daily_loading)

        # Transport time (assume 500km per day average)
        transport_days = max(1, distance_km / 500)

        return loading_days + transport_days

    def to_dict(self):
        """Convert quarry to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'coordinates': self.coordinates,
            'country': self.country,
            'region': self.region,
            'primary_rock_type': self.primary_rock_type.value,
            'mg_content_percent': self.mg_content_percent,
            'annual_capacity_tons': self.annual_capacity_tons,
            'available_capacity_tons': self.available_capacity_tons,
            'base_price_per_ton': self.base_price_per_ton,
            'effective_price_per_ton': self.effective_price_per_ton,
            'total_processing_cost_per_ton': self.total_processing_cost_per_ton,
            'can_crush_to_spec': self.can_crush_to_spec,
            'rail_access': self.rail_access,
            'highway_access_quality': self.highway_access_quality,
            'reliability_score': self.reliability_score,
            'sustainability_score': self.sustainability_score,
            'is_active': self.is_active
        }