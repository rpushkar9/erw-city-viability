"""City Model for ERW Platform

Represents metropolitan areas that serve as centers for ERW program analysis.
Each city connects to agricultural hinterlands and serves as an economic/policy hub.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from geoalchemy2 import Geometry
from datetime import datetime
from database import db

class City(db.Model):
    """Metropolitan area model for ERW viability analysis.

    Cities are the focal points for ERW analysis as they:
    - Connect to agricultural hinterlands (50-200km radius)
    - Serve as economic and policy centers
    - Provide transport hubs for quarry-to-farm logistics
    - House research and financial infrastructure
    """

    __tablename__ = 'cities'

    # Primary identification
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)
    country = Column(String(100), nullable=False)
    country_code = Column(String(3), nullable=False)

    # Geographic data
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    boundary = Column(Geometry('POLYGON', srid=4326))  # City administrative boundary

    # Metropolitan characteristics
    population = Column(Integer)  # Metropolitan population
    agricultural_gdp_millions = Column(Float)  # Regional agricultural GDP in millions USD
    avg_farm_labor_cost_per_hour = Column(Float)  # USD per hour

    # Infrastructure ratings (0.0 to 1.0)
    transport_infrastructure_score = Column(Float)  # Rail/highway quality to hinterland
    research_infrastructure_score = Column(Float)   # Universities, extension services
    policy_support_score = Column(Float)            # Carbon pricing, ag subsidies

    # Climate data
    avg_annual_rainfall_mm = Column(Float)
    avg_annual_temperature_c = Column(Float)
    growing_season_length_days = Column(Integer)

    # ERW-specific metrics
    nearest_quarry_distance_km = Column(Float)      # Distance to nearest basalt/olivine quarry
    quarry_capacity_tons_per_year = Column(Integer) # Available rock production capacity

    # Regional agricultural context
    total_hinterland_area_km2 = Column(Float)       # Agricultural area within 200km
    cereal_crop_area_km2 = Column(Float)            # Corn, wheat, rice areas (best for ERW)
    permanent_crop_area_km2 = Column(Float)         # Orchards, vineyards
    avg_farm_size_hectares = Column(Float)          # Average farm size in region

    # Administrative
    tier = Column(Integer, default=3)               # 1=Megacity, 2=Regional, 3=Emerging
    is_active = Column(Boolean, default=True)       # Include in analysis
    notes = Column(Text)                            # Additional context
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<City {self.name}, {self.country}>'

    def __str__(self):
        return f'{self.name}, {self.country}'

    @property
    def hinterland_agricultural_intensity(self):
        """Calculate agricultural intensity as crop area / total hinterland."""
        if not self.total_hinterland_area_km2:
            return 0.0

        total_crop_area = (self.cereal_crop_area_km2 or 0) + (self.permanent_crop_area_km2 or 0)
        return total_crop_area / self.total_hinterland_area_km2

    @property
    def coordinates(self):
        """Return (latitude, longitude) tuple."""
        return (self.latitude, self.longitude)

    @property
    def display_population(self):
        """Format population for display."""
        if not self.population:
            return "Unknown"

        if self.population >= 1_000_000:
            return f"{self.population / 1_000_000:.1f}M"
        elif self.population >= 1_000:
            return f"{self.population / 1_000:.0f}K"
        else:
            return str(self.population)

    def to_dict(self):
        """Convert city to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'country': self.country,
            'country_code': self.country_code,
            'coordinates': self.coordinates,
            'population': self.population,
            'population_display': self.display_population,
            'tier': self.tier,
            'agricultural_gdp_millions': self.agricultural_gdp_millions,
            'hinterland_area_km2': self.total_hinterland_area_km2,
            'cereal_crop_area_km2': self.cereal_crop_area_km2,
            'nearest_quarry_distance_km': self.nearest_quarry_distance_km,
            'avg_annual_rainfall_mm': self.avg_annual_rainfall_mm,
            'avg_annual_temperature_c': self.avg_annual_temperature_c,
            'agricultural_intensity': self.hinterland_agricultural_intensity,
            'is_active': self.is_active
        }