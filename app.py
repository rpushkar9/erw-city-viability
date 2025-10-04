# app.py - ERW City Viability Analysis Platform

from flask import Flask, jsonify, request
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# Initialize database
from database import init_db
db = init_db(app)

# Import models after db initialization
from models.city import City
from models.agricultural_region import AgriculturalRegion
from models.quarry import Quarry
from models.transport_route import TransportRoute
from models.erw_score import ERWScore

@app.route("/")
def home():
    """Welcome endpoint with platform information."""
    return jsonify({
        "message": "ERW City Viability Analysis Platform",
        "description": "Analyzing metropolitan areas for Enhanced Rock Weathering implementation potential",
        "version": "1.0",
        "endpoints": {
            "cities": "/api/cities",
            "health": "/api/health",
            "documentation": "/api/docs"
        }
    })

@app.route("/api/health")
def health_check():
    """Health check endpoint for monitoring."""
    try:
        # Test database connection
        city_count = City.query.count()
        score_count = ERWScore.query.count()

        return jsonify({
            "status": "healthy",
            "database": "connected",
            "cities_loaded": city_count,
            "scores_calculated": score_count,
            "timestamp": db.func.now()
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": db.func.now()
        }), 500

@app.route("/api/cities")
def list_cities():
    """List all cities with basic ERW information."""
    try:
        # Query parameters
        limit = request.args.get('limit', 30, type=int)
        sort_by = request.args.get('sort', 'name')
        direction = request.args.get('dir', 'asc')
        tier = request.args.get('tier', type=int)

        # Build query
        query = City.query.filter(City.is_active == True)

        if tier:
            query = query.filter(City.tier == tier)

        # Apply sorting
        if sort_by == 'erw_score' and direction == 'desc':
            # Join with ERW scores for sorting
            query = query.join(ERWScore, City.id == ERWScore.city_id, isouter=True)\
                        .order_by(ERWScore.total_score.desc().nullslast())
        elif sort_by == 'name':
            if direction == 'desc':
                query = query.order_by(City.name.desc())
            else:
                query = query.order_by(City.name.asc())

        cities = query.limit(limit).all()

        # Convert to JSON
        city_data = []
        for city in cities:
            city_dict = city.to_dict()

            # Add ERW score if available
            if hasattr(city, 'erw_score') and city.erw_score:
                city_dict['erw_score'] = city.erw_score.total_score
                city_dict['global_rank'] = city.erw_score.global_rank
                city_dict['grade'] = city.erw_score.grade_letter

            city_data.append(city_dict)

        return jsonify({
            "cities": city_data,
            "total_count": len(city_data),
            "filters": {
                "tier": tier,
                "sort": sort_by,
                "direction": direction
            }
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/cities/<int:city_id>")
def get_city_details(city_id):
    """Get detailed information for a specific city."""
    try:
        city = City.query.get_or_404(city_id)

        # Get city data
        city_data = city.to_dict()

        # Add ERW score details
        if hasattr(city, 'erw_score') and city.erw_score:
            city_data['erw_analysis'] = city.erw_score.to_dict(include_details=True)

        # Add agricultural regions
        regions = [region.to_dict() for region in city.agricultural_regions if region.is_active]
        city_data['agricultural_regions'] = regions

        return jsonify(city_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/cities/rankings")
def city_rankings():
    """Get global ERW city rankings."""
    try:
        # Get cities with ERW scores, ordered by score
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
                "score": score.total_score,
                "grade": score.grade_letter,
                "hinterland_area_km2": city.total_hinterland_area_km2,
                "co2_potential_tons": score.annual_co2_removal_potential_tons,
                "cost_per_ton_co2": score.estimated_cost_per_ton_co2,
                "key_advantages": score.top_strengths[:2] if score.top_strengths else []
            })

        return jsonify({
            "rankings": rankings,
            "total_cities": len(rankings),
            "last_updated": None  # Will be added when we have actual data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.cli.command('init-db')
def init_database():
    """Initialize database tables."""
    print("Creating database tables...")
    db.create_all()
    print("Database tables created successfully!")

@app.cli.command('reset-db')
def reset_database():
    """Reset database (drop and recreate all tables)."""
    print("Dropping all tables...")
    db.drop_all()
    print("Creating new tables...")
    db.create_all()
    print("Database reset complete!")

if __name__ == "__main__":
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
        print("Database tables ready!")

    app.run(debug=True, host='0.0.0.0', port=5000)

