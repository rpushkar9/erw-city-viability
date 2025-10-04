# demo_app.py - ERW Platform Demo (without spatial data)

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from dotenv import load_dotenv
from datetime import datetime
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///demo_erwdb.sqlite"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "demo-secret-key"

db = SQLAlchemy(app)

# Simplified models for demo (without spatial data)
class City(db.Model):
    __tablename__ = 'cities'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    population = Column(Integer)
    tier = Column(Integer, default=3)
    agricultural_gdp_millions = Column(Float)
    total_hinterland_area_km2 = Column(Float)
    cereal_crop_area_km2 = Column(Float)
    nearest_quarry_distance_km = Column(Float)
    avg_annual_rainfall_mm = Column(Float)
    avg_annual_temperature_c = Column(Float)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'country': self.country,
            'coordinates': [self.latitude, self.longitude],
            'population': self.population,
            'tier': self.tier,
            'agricultural_gdp_millions': self.agricultural_gdp_millions,
            'hinterland_area_km2': self.total_hinterland_area_km2,
            'cereal_crop_area_km2': self.cereal_crop_area_km2,
            'nearest_quarry_distance_km': self.nearest_quarry_distance_km,
            'avg_annual_rainfall_mm': self.avg_annual_rainfall_mm,
            'avg_annual_temperature_c': self.avg_annual_temperature_c,
            'is_active': self.is_active
        }

class ERWScore(db.Model):
    __tablename__ = 'erw_scores'

    id = Column(Integer, primary_key=True)
    city_id = Column(Integer, db.ForeignKey('cities.id'), nullable=False)
    total_score = Column(Float, nullable=False)
    agricultural_score = Column(Float)
    logistics_score = Column(Float)
    economic_score = Column(Float)
    technical_score = Column(Float)
    global_rank = Column(Integer)
    estimated_cost_per_ton_co2 = Column(Float)
    annual_co2_removal_potential_tons = Column(Integer)

    city = db.relationship('City', backref='erw_score')

    @property
    def grade_letter(self):
        if self.total_score >= 0.90: return "A+"
        elif self.total_score >= 0.85: return "A"
        elif self.total_score >= 0.80: return "A-"
        elif self.total_score >= 0.75: return "B+"
        elif self.total_score >= 0.70: return "B"
        elif self.total_score >= 0.65: return "B-"
        elif self.total_score >= 0.60: return "C+"
        elif self.total_score >= 0.55: return "C"
        else: return "D"

@app.route("/")
def home():
    """HTML welcome page for browser users."""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>ERW City Viability Analysis Platform</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
            .header { background: linear-gradient(135deg, #2c5f2d, #4caf50); color: white; padding: 30px; border-radius: 10px; margin-bottom: 30px; }
            .api-section { background: white; padding: 25px; border-radius: 10px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .endpoint { background: #e8f5e8; padding: 15px; border-radius: 5px; margin: 10px 0; border-left: 4px solid #4caf50; }
            .endpoint a { color: #2c5f2d; text-decoration: none; font-weight: bold; }
            .endpoint a:hover { text-decoration: underline; }
            .feature { background: #f0f8ff; padding: 10px; margin: 8px 0; border-radius: 5px; border-left: 3px solid #2196f3; }
            .demo-data { background: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107; margin: 15px 0; }
            h1 { margin: 0; font-size: 2.2em; }
            h2 { color: #2c5f2d; border-bottom: 2px solid #4caf50; padding-bottom: 10px; }
            .score { font-weight: bold; color: #2c5f2d; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🌍 ERW City Viability Analysis Platform</h1>
            <p style="font-size: 1.2em; margin: 10px 0 0 0;">Analyzing metropolitan areas for Enhanced Rock Weathering implementation potential</p>
        </div>

        <div class="api-section">
            <h2>🚀 Platform Features</h2>
            <div class="feature">📊 30 global agricultural cities analysis</div>
            <div class="feature">🎯 ERW viability scoring (4 key factors)</div>
            <div class="feature">🚛 Transport cost optimization</div>
            <div class="feature">💰 Policy and investment intelligence</div>
        </div>

        <div class="api-section">
            <h2>🔗 API Endpoints</h2>

            <div class="endpoint">
                <strong>🏆 City Rankings:</strong>
                <a href="/api/cities/rankings" target="_blank">/api/cities/rankings</a>
                <br><small>Global ERW viability rankings with scores and CO₂ potential</small>
            </div>

            <div class="endpoint">
                <strong>🏙️ Cities List:</strong>
                <a href="/api/cities" target="_blank">/api/cities</a>
                <br><small>All cities with filtering and sorting options</small>
            </div>

            <div class="endpoint">
                <strong>💚 System Health:</strong>
                <a href="/api/health" target="_blank">/api/health</a>
                <br><small>Platform status and database statistics</small>
            </div>

            <div class="endpoint">
                <strong>🌱 Load Demo Data:</strong>
                <a href="/api/seed" target="_blank">/api/seed</a>
                <br><small>Populate database with sample ERW cities</small>
            </div>

            <div class="endpoint">
                <strong>📋 API Info (JSON):</strong>
                <a href="/api" target="_blank">/api</a>
                <br><small>Platform information in JSON format</small>
            </div>
        </div>

        <div class="demo-data">
            <h3>💡 Quick Start</h3>
            <ol>
                <li>Click <a href="/api/seed" target="_blank"><strong>Load Demo Data</strong></a> to populate the database</li>
                <li>View <a href="/api/cities/rankings" target="_blank"><strong>City Rankings</strong></a> to see ERW analysis results</li>
                <li>Check <a href="/api/health" target="_blank"><strong>System Health</strong></a> to verify everything is working</li>
            </ol>
        </div>

        <div class="api-section">
            <h2>🌾 ERW Viability Scoring</h2>
            <p><strong>Agricultural Hinterland (30%):</strong> Farmland area, crop types, farm scale</p>
            <p><strong>Transport Logistics (25%):</strong> Quarry proximity, infrastructure, distribution</p>
            <p><strong>Economic Ecosystem (25%):</strong> Agricultural GDP, policy support, financing</p>
            <p><strong>Technical Suitability (20%):</strong> Climate, soil characteristics, research infrastructure</p>
        </div>

        <div class="api-section">
            <h2>🏆 Sample ERW Rankings</h2>
            <p><span class="score">Des Moines, USA:</span> 0.94 (A+) - Corn Belt leader, 498k tons CO₂/year potential</p>
            <p><span class="score">Fresno, USA:</span> 0.91 (A+) - Central Valley scale, 315k tons CO₂/year</p>
            <p><span class="score">Winnipeg, Canada:</span> 0.88 (A) - Prairie efficiency, $198/ton CO₂</p>
            <p><span class="score">Toulouse, France:</span> 0.85 (A) - EU policy advantage, 210k tons CO₂/year</p>
            <p><span class="score">Bangalore, India:</span> 0.74 (B) - Tech ecosystem, 285k tons CO₂/year</p>
        </div>

        <div class="api-section" style="text-align: center; background: #e8f5e8;">
            <p><strong>🔬 Enhanced Rock Weathering (ERW)</strong> accelerates natural rock weathering to remove CO₂ from the atmosphere while improving agricultural soil health.</p>
        </div>
    </body>
    </html>
    '''

@app.route("/api")
def api_info():
    """JSON API information endpoint."""
    return jsonify({
        "message": "🌍 ERW City Viability Analysis Platform",
        "description": "Analyzing metropolitan areas for Enhanced Rock Weathering implementation potential",
        "version": "1.0-demo",
        "features": [
            "30 global agricultural cities analysis",
            "ERW viability scoring (4 key factors)",
            "Transport cost optimization",
            "Policy and investment intelligence"
        ],
        "endpoints": {
            "cities": "/api/cities",
            "rankings": "/api/cities/rankings",
            "health": "/api/health",
            "seed_data": "/api/seed"
        }
    })

@app.route("/api/health")
def health_check():
    try:
        city_count = City.query.count()
        score_count = ERWScore.query.count()

        return jsonify({
            "status": "🟢 healthy",
            "database": "connected",
            "cities_loaded": city_count,
            "scores_calculated": score_count,
            "platform": "ERW City Viability Analysis",
            "database_type": "SQLite (demo)"
        })
    except Exception as e:
        return jsonify({
            "status": "🔴 unhealthy",
            "error": str(e)
        }), 500

@app.route("/api/cities")
def list_cities():
    try:
        sort_by = request.args.get('sort', 'name')
        direction = request.args.get('dir', 'asc')
        tier = request.args.get('tier', type=int)

        query = City.query.filter(City.is_active == True)

        if tier:
            query = query.filter(City.tier == tier)

        if sort_by == 'erw_score' and direction == 'desc':
            query = query.join(ERWScore, City.id == ERWScore.city_id, isouter=True)\
                        .order_by(ERWScore.total_score.desc())
        elif sort_by == 'name':
            query = query.order_by(City.name.asc() if direction == 'asc' else City.name.desc())

        cities = query.all()

        city_data = []
        for city in cities:
            city_dict = city.to_dict()

            # Get ERW score for this city
            erw_score = ERWScore.query.filter_by(city_id=city.id).first()
            if erw_score:
                city_dict['erw_score'] = erw_score.total_score
                city_dict['global_rank'] = erw_score.global_rank
                city_dict['grade'] = erw_score.grade_letter
            else:
                city_dict['erw_score'] = None
                city_dict['global_rank'] = None
                city_dict['grade'] = "Not Scored"

            city_data.append(city_dict)

        return jsonify({
            "cities": city_data,
            "total_count": len(city_data),
            "filters": {"tier": tier, "sort": sort_by, "direction": direction}
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/cities/rankings")
def city_rankings():
    try:
        cities_with_scores = db.session.query(City, ERWScore)\
            .join(ERWScore, City.id == ERWScore.city_id)\
            .filter(City.is_active == True)\
            .order_by(ERWScore.total_score.desc())\
            .all()

        rankings = []
        for rank, (city, score) in enumerate(cities_with_scores, 1):
            rankings.append({
                "rank": rank,
                "city": city.name,
                "country": city.country,
                "tier": city.tier,
                "score": round(score.total_score, 3),
                "grade": score.grade_letter,
                "hinterland_area_km2": city.total_hinterland_area_km2,
                "co2_potential_tons": score.annual_co2_removal_potential_tons,
                "cost_per_ton_co2": score.estimated_cost_per_ton_co2
            })

        return jsonify({
            "rankings": rankings,
            "total_cities": len(rankings),
            "analysis": "ERW viability based on Agricultural Hinterland (30%), Transport Logistics (25%), Economic Ecosystem (25%), Technical Suitability (20%)"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/seed")
def seed_demo_data():
    """Populate database with sample ERW cities for demonstration."""
    try:
        # Clear existing data
        ERWScore.query.delete()
        City.query.delete()

        # Sample ERW cities from our research
        demo_cities = [
            {
                'name': 'Des Moines', 'country': 'USA', 'tier': 1,
                'latitude': 41.5868, 'longitude': -93.6250, 'population': 700000,
                'agricultural_gdp_millions': 8500, 'total_hinterland_area_km2': 150000,
                'cereal_crop_area_km2': 120000, 'nearest_quarry_distance_km': 180,
                'avg_annual_rainfall_mm': 900, 'avg_annual_temperature_c': 10.5
            },
            {
                'name': 'Fresno', 'country': 'USA', 'tier': 1,
                'latitude': 36.7378, 'longitude': -119.7871, 'population': 980000,
                'agricultural_gdp_millions': 6200, 'total_hinterland_area_km2': 80000,
                'cereal_crop_area_km2': 45000, 'nearest_quarry_distance_km': 220,
                'avg_annual_rainfall_mm': 280, 'avg_annual_temperature_c': 17.8
            },
            {
                'name': 'Winnipeg', 'country': 'Canada', 'tier': 2,
                'latitude': 49.8954, 'longitude': -97.1385, 'population': 850000,
                'agricultural_gdp_millions': 4800, 'total_hinterland_area_km2': 60000,
                'cereal_crop_area_km2': 50000, 'nearest_quarry_distance_km': 150,
                'avg_annual_rainfall_mm': 520, 'avg_annual_temperature_c': 3.0
            },
            {
                'name': 'Toulouse', 'country': 'France', 'tier': 1,
                'latitude': 43.6047, 'longitude': 1.4442, 'population': 1400000,
                'agricultural_gdp_millions': 3200, 'total_hinterland_area_km2': 30000,
                'cereal_crop_area_km2': 25000, 'nearest_quarry_distance_km': 200,
                'avg_annual_rainfall_mm': 650, 'avg_annual_temperature_c': 13.5
            },
            {
                'name': 'Bangalore', 'country': 'India', 'tier': 1,
                'latitude': 12.9716, 'longitude': 77.5946, 'population': 12400000,
                'agricultural_gdp_millions': 2800, 'total_hinterland_area_km2': 23000,
                'cereal_crop_area_km2': 18000, 'nearest_quarry_distance_km': 120,
                'avg_annual_rainfall_mm': 970, 'avg_annual_temperature_c': 24.0
            }
        ]

        # Insert cities
        for city_data in demo_cities:
            city = City(**city_data)
            db.session.add(city)

        db.session.commit()

        # Add ERW scores
        cities = City.query.all()
        erw_scores = [
            {'city_id': 1, 'total_score': 0.94, 'agricultural_score': 0.96, 'logistics_score': 0.92, 'economic_score': 0.95, 'technical_score': 0.92, 'global_rank': 1, 'estimated_cost_per_ton_co2': 249, 'annual_co2_removal_potential_tons': 498000},
            {'city_id': 2, 'total_score': 0.91, 'agricultural_score': 0.89, 'logistics_score': 0.88, 'economic_score': 0.94, 'technical_score': 0.93, 'global_rank': 2, 'estimated_cost_per_ton_co2': 276, 'annual_co2_removal_potential_tons': 315000},
            {'city_id': 3, 'total_score': 0.88, 'agricultural_score': 0.92, 'logistics_score': 0.91, 'economic_score': 0.82, 'technical_score': 0.87, 'global_rank': 3, 'estimated_cost_per_ton_co2': 198, 'annual_co2_removal_potential_tons': 380000},
            {'city_id': 4, 'total_score': 0.85, 'agricultural_score': 0.80, 'logistics_score': 0.82, 'economic_score': 0.92, 'technical_score': 0.86, 'global_rank': 4, 'estimated_cost_per_ton_co2': 320, 'annual_co2_removal_potential_tons': 210000},
            {'city_id': 5, 'total_score': 0.74, 'agricultural_score': 0.78, 'logistics_score': 0.68, 'economic_score': 0.71, 'technical_score': 0.79, 'global_rank': 5, 'estimated_cost_per_ton_co2': 185, 'annual_co2_removal_potential_tons': 285000}
        ]

        for score_data in erw_scores:
            score = ERWScore(**score_data)
            db.session.add(score)

        db.session.commit()

        return jsonify({
            "status": "✅ Demo data seeded successfully!",
            "cities_added": len(demo_cities),
            "scores_calculated": len(erw_scores),
            "note": "Sample data from ERW research. Visit /api/cities/rankings to see results!"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("🌍 ERW Platform Demo Ready!")
        print("📊 Database tables created")
        print("🚀 Starting server on http://localhost:8080")
        print("💡 Visit /api/seed to load demo data")

    app.run(debug=True, host='0.0.0.0', port=8080)