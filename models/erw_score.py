"""ERW Score Model for ERW Platform

Stores calculated ERW viability scores for cities based on comprehensive analysis
of agricultural, logistical, economic, and technical factors.
"""

from sqlalchemy import Column, Integer, Float, Text, DateTime, Boolean, ForeignKey, String
from sqlalchemy.orm import relationship
from datetime import datetime
from database import db

class ERWScore(db.Model):
    """ERW viability score model for metropolitan areas.

    Stores comprehensive scoring based on the four key ERW viability factors:
    1. Agricultural Hinterland Potential (30%)
    2. Transport/Logistics Network (25%)
    3. Economic & Policy Ecosystem (25%)
    4. Environmental & Technical Suitability (20%)
    """

    __tablename__ = 'erw_scores'

    # Primary identification
    id = Column(Integer, primary_key=True)

    # Associated city
    city_id = Column(Integer, ForeignKey('cities.id'), nullable=False, unique=True)
    city = relationship("City", backref="erw_score")

    # Overall ERW viability score (0.0 to 1.0)
    total_score = Column(Float, nullable=False, index=True)

    # Component scores (0.0 to 1.0)
    agricultural_score = Column(Float, nullable=False)      # 30% weight
    logistics_score = Column(Float, nullable=False)         # 25% weight
    economic_score = Column(Float, nullable=False)          # 25% weight
    technical_score = Column(Float, nullable=False)         # 20% weight

    # Detailed agricultural metrics
    hinterland_area_score = Column(Float)           # Size of agricultural hinterland
    crop_suitability_score = Column(Float)          # Cereal crops percentage
    farm_scale_score = Column(Float)                # Average farm size
    agricultural_intensity_score = Column(Float)    # Crop area / total area

    # Detailed logistics metrics
    quarry_proximity_score = Column(Float)          # Distance to nearest quarry
    transport_infrastructure_score = Column(Float)  # Road/rail quality
    processing_capacity_score = Column(Float)       # Rock crushing facilities
    distribution_efficiency_score = Column(Float)   # Ability to reach scattered farms

    # Detailed economic metrics
    agricultural_gdp_score = Column(Float)          # Scale of regional agriculture
    policy_support_score = Column(Float)            # Government incentives/carbon pricing
    financial_infrastructure_score = Column(Float)  # Agricultural lending availability
    labor_market_score = Column(Float)              # Skilled agricultural workforce

    # Detailed technical metrics
    climate_suitability_score = Column(Float)       # Rainfall, temperature for ERW
    soil_characteristics_score = Column(Float)      # pH, mineral content
    research_infrastructure_score = Column(Float)   # Universities, extension services
    regulatory_environment_score = Column(Float)    # Environmental approvals, carbon credits

    # Calculated economic projections
    estimated_cost_per_ton_co2 = Column(Float)     # USD per ton CO2 removed
    annual_co2_removal_potential_tons = Column(Integer)  # Max annual CO2 removal
    estimated_participating_farms = Column(Integer) # Number of farms that could participate
    estimated_jobs_created = Column(Integer)        # Direct and indirect employment

    # Risk factors
    transport_cost_risk = Column(Float)             # 0.0-1.0, fuel price sensitivity
    climate_change_risk = Column(Float)             # 0.0-1.0, future climate impact
    policy_stability_risk = Column(Float)           # 0.0-1.0, political risk
    market_adoption_risk = Column(Float)            # 0.0-1.0, farmer acceptance risk

    # Ranking and comparison
    global_rank = Column(Integer)                   # Rank among all cities (1-30)
    tier_rank = Column(Integer)                     # Rank within city tier
    sustainability_grade = Column(String(2))       # A+ to F grade for sustainability

    # Metadata
    calculation_version = Column(String(10), default="1.0")  # Algorithm version
    last_calculated = Column(DateTime, default=datetime.utcnow)
    is_current = Column(Boolean, default=True)      # Is this the current score?
    notes = Column(Text)                            # Additional context
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<ERWScore {self.city.name}: {self.total_score:.3f}>'

    def __str__(self):
        return f'{self.city.name} ERW Score: {self.total_score:.3f}'

    @property
    def score_percentage(self):
        """Return total score as percentage."""
        return self.total_score * 100

    @property
    def grade_letter(self):
        """Convert total score to letter grade."""
        if self.total_score >= 0.90:
            return "A+"
        elif self.total_score >= 0.85:
            return "A"
        elif self.total_score >= 0.80:
            return "A-"
        elif self.total_score >= 0.75:
            return "B+"
        elif self.total_score >= 0.70:
            return "B"
        elif self.total_score >= 0.65:
            return "B-"
        elif self.total_score >= 0.60:
            return "C+"
        elif self.total_score >= 0.55:
            return "C"
        elif self.total_score >= 0.50:
            return "C-"
        elif self.total_score >= 0.40:
            return "D"
        else:
            return "F"

    @property
    def weighted_component_scores(self):
        """Return component scores with their weights applied."""
        return {
            'agricultural': self.agricultural_score * 0.30,
            'logistics': self.logistics_score * 0.25,
            'economic': self.economic_score * 0.25,
            'technical': self.technical_score * 0.20
        }

    @property
    def top_strengths(self):
        """Identify top 3 strength areas."""
        component_scores = {
            'Agricultural Hinterland': self.agricultural_score,
            'Logistics Network': self.logistics_score,
            'Economic Ecosystem': self.economic_score,
            'Technical Suitability': self.technical_score
        }

        sorted_scores = sorted(component_scores.items(), key=lambda x: x[1], reverse=True)
        return [name for name, score in sorted_scores[:3]]

    @property
    def improvement_areas(self):
        """Identify areas needing improvement."""
        component_scores = {
            'Agricultural Hinterland': self.agricultural_score,
            'Logistics Network': self.logistics_score,
            'Economic Ecosystem': self.economic_score,
            'Technical Suitability': self.technical_score
        }

        # Return components scoring below 0.7
        return [name for name, score in component_scores.items() if score < 0.7]

    def calculate_implementation_priority(self):
        """Calculate implementation priority based on score and impact potential."""
        # Higher score + higher CO2 potential = higher priority
        score_factor = self.total_score
        impact_factor = min(1.0, (self.annual_co2_removal_potential_tons or 0) / 1_000_000)

        return (score_factor * 0.7) + (impact_factor * 0.3)

    def estimate_program_scale(self, participation_rate=0.10):
        """Estimate ERW program scale at given participation rate.

        Args:
            participation_rate: Fraction of suitable area participating (0.0-1.0)

        Returns:
            Dictionary with program scale estimates
        """
        if not self.city or not self.city.total_hinterland_area_km2:
            return {"error": "Insufficient city data"}

        # Estimate suitable area (cereal crops with good access)
        total_hinterland = self.city.total_hinterland_area_km2
        cereal_area = self.city.cereal_crop_area_km2 or (total_hinterland * 0.3)
        suitable_area = cereal_area * (self.logistics_score or 0.5)

        # Calculate program area
        program_area_km2 = suitable_area * participation_rate
        program_area_hectares = program_area_km2 * 100

        # Basalt requirements (3 tons/hectare typical)
        annual_basalt_tons = program_area_hectares * 3

        # CO2 removal (0.33 tons CO2 per ton basalt typical)
        annual_co2_removal = annual_basalt_tons * 0.33

        return {
            "participation_rate": participation_rate,
            "program_area_km2": program_area_km2,
            "program_area_hectares": program_area_hectares,
            "annual_basalt_tons": annual_basalt_tons,
            "annual_co2_removal_tons": annual_co2_removal,
            "estimated_cost_millions": annual_co2_removal * (self.estimated_cost_per_ton_co2 or 250) / 1_000_000
        }

    def to_dict(self, include_details=False):
        """Convert ERW score to dictionary for API responses.

        Args:
            include_details: Include detailed component scores
        """
        base_data = {
            'id': self.id,
            'city_id': self.city_id,
            'city_name': self.city.name if self.city else None,
            'city_country': self.city.country if self.city else None,
            'total_score': self.total_score,
            'score_percentage': self.score_percentage,
            'grade_letter': self.grade_letter,
            'global_rank': self.global_rank,
            'tier_rank': self.tier_rank,
            'sustainability_grade': self.sustainability_grade,
            'estimated_cost_per_ton_co2': self.estimated_cost_per_ton_co2,
            'annual_co2_removal_potential_tons': self.annual_co2_removal_potential_tons,
            'top_strengths': self.top_strengths,
            'improvement_areas': self.improvement_areas,
            'last_calculated': self.last_calculated.isoformat() if self.last_calculated else None
        }

        if include_details:
            base_data.update({
                'component_scores': {
                    'agricultural': self.agricultural_score,
                    'logistics': self.logistics_score,
                    'economic': self.economic_score,
                    'technical': self.technical_score
                },
                'detailed_scores': {
                    'hinterland_area': self.hinterland_area_score,
                    'crop_suitability': self.crop_suitability_score,
                    'quarry_proximity': self.quarry_proximity_score,
                    'transport_infrastructure': self.transport_infrastructure_score,
                    'policy_support': self.policy_support_score,
                    'climate_suitability': self.climate_suitability_score,
                    'research_infrastructure': self.research_infrastructure_score
                },
                'risk_factors': {
                    'transport_cost_risk': self.transport_cost_risk,
                    'climate_change_risk': self.climate_change_risk,
                    'policy_stability_risk': self.policy_stability_risk,
                    'market_adoption_risk': self.market_adoption_risk
                }
            })

        return base_data