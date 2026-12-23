# app/models_geo.py
from app import db
from sqlalchemy.dialects.mysql import JSON


class GeoPoint(db.Model):
    __tablename__ = "geo_points"
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, index=True, nullable=False)
    source = db.Column(db.String(64), index=True)      # 'glsa', 'yelp', 'csv', 'manual', etc.
    name = db.Column(db.String(255))
    email = db.Column(db.String(255))
    phone = db.Column(db.String(64))
    address = db.Column(db.String(255))
    city = db.Column(db.String(128))
    state = db.Column(db.String(32))
    zip = db.Column(db.String(16), index=True)
    lat = db.Column(db.Float, index=True)
    lng = db.Column(db.Float, index=True)
    weight = db.Column(db.Integer, default=1)          # density/importance weight
    label = db.Column(db.String(255))                  # display label
    occurred_at = db.Column(db.DateTime)               # when the lead/job happened
    raw = db.Column(JSON)                              # original payload if any
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())


class AccountLocation(db.Model):
    """Verified business location for an account — used for maps and geo-targeting."""
    __tablename__ = "account_locations"
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), unique=True, nullable=False, index=True)
    # Raw address fields
    address = db.Column(db.String(255))
    city = db.Column(db.String(128))
    state = db.Column(db.String(64))
    zip = db.Column(db.String(16))
    country = db.Column(db.String(64), default="US")
    # Geocoded coordinates
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    # Google Places data (populated when API key is set)
    place_id = db.Column(db.String(255))
    place_name = db.Column(db.String(255))
    maps_uri = db.Column(db.String(512))
    # Service area radius (miles) for density analysis
    service_radius_miles = db.Column(db.Integer, default=25)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())


class ZipBoundary(db.Model):
    """Centroid and optional polygon for zip code rendering."""
    __tablename__ = "zip_boundaries"
    id = db.Column(db.Integer, primary_key=True)
    zip = db.Column(db.String(16), unique=True, index=True)
    centroid_lat = db.Column(db.Float)
    centroid_lng = db.Column(db.Float)
    polygon_geojson = db.Column(db.Text)
