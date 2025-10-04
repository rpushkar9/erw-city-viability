"""Transport Route Model for ERW Platform

Represents transport connections between quarries and agricultural regions.
Transport costs often dominate ERW program economics, making route optimization critical.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey, Enum
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
import enum
from database import db

class TransportMode(enum.Enum):
    """Primary transport modes for ERW material delivery."""
    TRUCK = "truck"
    RAIL = "rail"
    BARGE = "barge"
    MULTIMODAL = "multimodal"

class TransportRoute(db.Model):
    """Transport route model for quarry-to-farm ERW logistics.

    Routes define the transport connections between rock quarries and
    agricultural regions, including costs, capacity, and infrastructure quality.
    """

    __tablename__ = 'transport_routes'

    # Primary identification
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)

    # Route endpoints
    quarry_id = Column(Integer, ForeignKey('quarries.id'), nullable=False)
    quarry = relationship("Quarry", backref="transport_routes")

    agricultural_region_id = Column(Integer, ForeignKey('agricultural_regions.id'), nullable=False)
    agricultural_region = relationship("AgriculturalRegion", backref="transport_routes")

    # Route geometry and characteristics
    route_geometry = Column(Geometry('LINESTRING', srid=4326))  # Actual route path
    distance_km = Column(Float, nullable=False)
    primary_transport_mode = Column(Enum(TransportMode), nullable=False)

    # Infrastructure quality
    road_quality_score = Column(Float)                 # 0.0-1.0, highway vs rural road
    rail_infrastructure_score = Column(Float)          # 0.0-1.0, if rail is used
    bridge_weight_restrictions = Column(Boolean, default=False)
    seasonal_accessibility = Column(Float)             # 0.0-1.0, weather impact

    # Economic factors
    base_cost_per_km_per_ton = Column(Float)          # USD per km per ton
    fuel_cost_factor = Column(Float, default=1.0)     # Multiplier for fuel price changes
    toll_costs_total = Column(Float)                   # Total tolls for full route
    loading_unloading_cost_per_ton = Column(Float)    # Terminal handling costs

    # Capacity and timing
    max_load_tons_per_trip = Column(Integer)          # Vehicle/train capacity
    trips_per_day_capacity = Column(Integer)          # Maximum trips per day
    avg_travel_time_hours = Column(Float)             # One-way travel time
    setup_time_hours = Column(Float)                  # Loading/unloading time

    # Operational factors
    driver_availability_score = Column(Float)         # 0.0-1.0, driver/operator availability
    equipment_availability_score = Column(Float)      # 0.0-1.0, truck/train availability
    reliability_score = Column(Float)                 # 0.0-1.0, on-time delivery record

    # Environmental impact
    co2_emissions_per_ton_km = Column(Float)          # kg CO2 per ton per km
    noise_impact_score = Column(Float)                # 0.0-1.0, community impact
    road_wear_impact_score = Column(Float)            # 0.0-1.0, infrastructure impact

    # Regulatory and permits
    permit_requirements = Column(Text)                # Special permits needed
    weight_restrictions_tons = Column(Integer)        # Maximum vehicle weight
    hours_restrictions = Column(String(100))          # Time-of-day restrictions

    # Administrative
    is_active = Column(Boolean, default=True)
    last_cost_update = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<TransportRoute {self.quarry.name} → {self.agricultural_region.name}>'

    def __str__(self):
        return f'{self.quarry.name} to {self.agricultural_region.name} ({self.distance_km:.0f}km)'

    @property
    def total_cost_per_ton(self):
        """Calculate total transport cost per ton including all factors."""
        # Base transport cost
        base_cost = (self.base_cost_per_km_per_ton or 0) * self.distance_km

        # Add fuel factor
        fuel_adjusted_cost = base_cost * (self.fuel_cost_factor or 1.0)

        # Add fixed costs per ton
        tolls_per_ton = (self.toll_costs_total or 0) / max(1, self.max_load_tons_per_trip or 1)
        handling_cost = self.loading_unloading_cost_per_ton or 0

        return fuel_adjusted_cost + tolls_per_ton + handling_cost

    @property
    def daily_capacity_tons(self):
        """Calculate maximum daily transport capacity."""
        if not self.trips_per_day_capacity or not self.max_load_tons_per_trip:
            return 0

        return self.trips_per_day_capacity * self.max_load_tons_per_trip

    @property
    def efficiency_score(self):
        """Calculate overall route efficiency (0.0-1.0)."""
        # Combine reliability, infrastructure, and capacity factors
        reliability = self.reliability_score or 0.5
        road_quality = self.road_quality_score or 0.5
        seasonal = self.seasonal_accessibility or 0.5
        equipment = self.equipment_availability_score or 0.5

        return (reliability + road_quality + seasonal + equipment) / 4

    def calculate_delivery_cost(self, tons_requested):
        """Calculate total cost to deliver specific tonnage.

        Args:
            tons_requested: Amount of material to transport

        Returns:
            Total delivery cost in USD
        """
        cost_per_ton = self.total_cost_per_ton
        return cost_per_ton * tons_requested

    def estimate_delivery_schedule(self, tons_requested):
        """Estimate delivery timeline for specific tonnage.

        Args:
            tons_requested: Amount of material to transport

        Returns:
            Dictionary with delivery timeline details
        """
        if not self.daily_capacity_tons:
            return {"error": "Route capacity not defined"}

        days_required = max(1, tons_requested / self.daily_capacity_tons)

        return {
            "tons_requested": tons_requested,
            "daily_capacity_tons": self.daily_capacity_tons,
            "days_required": days_required,
            "trips_required": max(1, tons_requested / (self.max_load_tons_per_trip or 1)),
            "avg_travel_time_hours": self.avg_travel_time_hours,
            "total_transport_time_hours": days_required * 24
        }

    def environmental_impact(self, tons_transported):
        """Calculate environmental impact of transporting material.

        Args:
            tons_transported: Amount of material moved

        Returns:
            Dictionary with environmental impact metrics
        """
        co2_per_ton_km = self.co2_emissions_per_ton_km or 0.1  # Default estimate
        total_co2_kg = co2_per_ton_km * tons_transported * self.distance_km

        return {
            "total_co2_emissions_kg": total_co2_kg,
            "co2_per_ton": total_co2_kg / tons_transported if tons_transported > 0 else 0,
            "noise_impact_score": self.noise_impact_score,
            "road_wear_impact_score": self.road_wear_impact_score
        }

    def to_dict(self):
        """Convert transport route to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name,
            'quarry_id': self.quarry_id,
            'quarry_name': self.quarry.name if self.quarry else None,
            'agricultural_region_id': self.agricultural_region_id,
            'region_name': self.agricultural_region.name if self.agricultural_region else None,
            'distance_km': self.distance_km,
            'primary_transport_mode': self.primary_transport_mode.value,
            'total_cost_per_ton': self.total_cost_per_ton,
            'daily_capacity_tons': self.daily_capacity_tons,
            'efficiency_score': self.efficiency_score,
            'road_quality_score': self.road_quality_score,
            'reliability_score': self.reliability_score,
            'seasonal_accessibility': self.seasonal_accessibility,
            'co2_emissions_per_ton_km': self.co2_emissions_per_ton_km,
            'is_active': self.is_active
        }