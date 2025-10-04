"""Agricultural Region Model for ERW Platform

Represents agricultural hinterlands associated with metropolitan areas.
These are the farming regions where ERW would actually be implemented.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
from database import db

class AgriculturalRegion(db.Model):
    """Agricultural hinterland model for ERW deployment analysis.

    Represents farming regions within economic transport range (typically 50-200km)
    of metropolitan centers where ERW programs would be implemented.
    """

    __tablename__ = 'agricultural_regions'

    # Primary identification
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    slug = Column(String(200), nullable=False, index=True)

    # Associated city
    city_id = Column(Integer, ForeignKey('cities.id'), nullable=False)
    city = relationship("City", backref="agricultural_regions")

    # Geographic data
    boundary = Column(Geometry('POLYGON', srid=4326))  # Region boundary
    centroid_latitude = Column(Float)
    centroid_longitude = Column(Float)
    distance_from_city_km = Column(Float)              # Distance to city center

    # Agricultural characteristics
    total_area_km2 = Column(Float, nullable=False)
    farmland_area_km2 = Column(Float)                  # Actually cultivated area
    cereal_area_km2 = Column(Float)                    # Corn, wheat, rice, barley
    oilseed_area_km2 = Column(Float)                   # Soy, rapeseed, sunflower
    permanent_crop_area_km2 = Column(Float)            # Orchards, vineyards
    pasture_area_km2 = Column(Float)                   # Grazing land

    # Farm structure
    avg_farm_size_hectares = Column(Float)
    total_farms = Column(Integer)
    large_farms_count = Column(Integer)                # >500 hectares (easier ERW adoption)

    # Soil characteristics (important for ERW effectiveness)
    avg_soil_ph = Column(Float)                        # 6.0-7.5 optimal for basalt weathering
    dominant_soil_type = Column(String(100))           # Clay, loam, sand, etc.
    soil_organic_matter_percent = Column(Float)

    # Climate data
    avg_annual_rainfall_mm = Column(Float)
    avg_growing_season_temp_c = Column(Float)
    frost_free_days = Column(Integer)

    # Economic data
    avg_crop_value_per_hectare_usd = Column(Float)     # Agricultural productivity
    labor_availability_score = Column(Float)           # 0.0-1.0, availability for ERW application

    # ERW suitability factors
    transport_access_score = Column(Float)              # 0.0-1.0, road/rail access quality
    erw_adoption_potential = Column(Float)              # 0.0-1.0, farmer willingness estimate
    regulatory_compatibility = Column(Float)            # 0.0-1.0, environmental regulations

    # Administrative
    is_active = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<AgriculturalRegion {self.name} ({self.city.name})>'

    def __str__(self):
        return f'{self.name} - {self.city.name} Hinterland'

    @property
    def agricultural_intensity(self):
        """Calculate farming intensity as farmland / total area."""
        if not self.total_area_km2:
            return 0.0
        return (self.farmland_area_km2 or 0) / self.total_area_km2

    @property
    def cereal_crop_percentage(self):
        """Percentage of farmland in cereal crops (best for ERW)."""
        if not self.farmland_area_km2:
            return 0.0
        return ((self.cereal_area_km2 or 0) / self.farmland_area_km2) * 100

    @property
    def estimated_erw_suitable_area_km2(self):
        """Estimate area suitable for ERW based on crop types and access."""
        # Focus on cereal crops with good transport access
        cereal_area = self.cereal_area_km2 or 0
        transport_factor = self.transport_access_score or 0.5
        return cereal_area * transport_factor

    @property
    def coordinates(self):
        """Return (latitude, longitude) tuple of centroid."""
        return (self.centroid_latitude, self.centroid_longitude)

    def calculate_basalt_demand_tons_per_year(self, application_rate_tons_per_km2=300):
        """Calculate annual basalt demand for ERW implementation.

        Args:
            application_rate_tons_per_km2: Typical basalt application rate
                                         (300 tons/km2 = 3 tons/hectare)
        """
        suitable_area = self.estimated_erw_suitable_area_km2
        return suitable_area * application_rate_tons_per_km2

    def estimate_transport_cost_per_ton_basalt(self, quarry_distance_km, cost_per_km_per_ton=0.18):
        """Estimate transport cost for basalt delivery.

        Args:
            quarry_distance_km: Distance from nearest quarry
            cost_per_km_per_ton: Transport cost rate (USD)
        """
        return quarry_distance_km * cost_per_km_per_ton

    def to_dict(self):
        """Convert agricultural region to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'city_id': self.city_id,
            'city_name': self.city.name if self.city else None,
            'coordinates': self.coordinates,
            'distance_from_city_km': self.distance_from_city_km,
            'total_area_km2': self.total_area_km2,
            'farmland_area_km2': self.farmland_area_km2,
            'cereal_area_km2': self.cereal_area_km2,
            'agricultural_intensity': self.agricultural_intensity,
            'cereal_crop_percentage': self.cereal_crop_percentage,
            'avg_soil_ph': self.avg_soil_ph,
            'avg_annual_rainfall_mm': self.avg_annual_rainfall_mm,
            'transport_access_score': self.transport_access_score,
            'erw_suitable_area_km2': self.estimated_erw_suitable_area_km2,
            'is_active': self.is_active
        }