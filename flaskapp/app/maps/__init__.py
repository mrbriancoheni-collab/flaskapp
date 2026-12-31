# app/maps/__init__.py
from __future__ import annotations

import csv, io, json, math
from collections import Counter, defaultdict
from typing import List, Dict, Any, Optional
from datetime import datetime

from flask import (
    Blueprint, render_template, request, jsonify,
    flash, session, current_app, redirect, url_for,
)
from sqlalchemy import text

from app import db
from app.auth.utils import login_required

maps_bp = Blueprint("maps_bp", __name__, template_folder="../../templates")


# ── helpers ──────────────────────────────────────────────────────────────────

def _account_id() -> Optional[int]:
    aid = session.get("account_id") or session.get("aid")
    if aid:
        try:
            return int(aid)
        except Exception:
            pass
    uid = session.get("user_id")
    if not uid:
        return None
    row = db.session.execute(
        text("SELECT account_id FROM users WHERE id=:id"), {"id": uid}
    ).fetchone()
    return int(row[0]) if row and row[0] is not None else None


def _ensure_geo_tables():
    """Create geo tables if they don't exist yet (safe no-op if present)."""
    stmts = [
        """CREATE TABLE IF NOT EXISTS geo_points (
            id INT AUTO_INCREMENT PRIMARY KEY,
            account_id INT NOT NULL,
            source VARCHAR(64),
            name VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(64),
            address VARCHAR(255),
            city VARCHAR(128),
            state VARCHAR(32),
            zip VARCHAR(16),
            lat FLOAT,
            lng FLOAT,
            weight INT DEFAULT 1,
            label VARCHAR(255),
            occurred_at DATETIME,
            raw JSON,
            created_at DATETIME DEFAULT NOW(),
            updated_at DATETIME DEFAULT NOW() ON UPDATE NOW(),
            INDEX idx_gp_account (account_id),
            INDEX idx_gp_source (source),
            INDEX idx_gp_zip (zip),
            INDEX idx_gp_lat (lat),
            INDEX idx_gp_lng (lng)
        )""",
        """CREATE TABLE IF NOT EXISTS account_locations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            account_id INT NOT NULL UNIQUE,
            address VARCHAR(255),
            city VARCHAR(128),
            state VARCHAR(64),
            zip VARCHAR(16),
            country VARCHAR(64) DEFAULT 'US',
            lat FLOAT,
            lng FLOAT,
            place_id VARCHAR(255),
            place_name VARCHAR(255),
            maps_uri VARCHAR(512),
            service_radius_miles INT DEFAULT 25,
            created_at DATETIME DEFAULT NOW(),
            updated_at DATETIME DEFAULT NOW() ON UPDATE NOW(),
            INDEX idx_al_account (account_id)
        )""",
        """CREATE TABLE IF NOT EXISTS account_zipcodes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            account_id INT NOT NULL,
            zipcode VARCHAR(16) NOT NULL,
            created_at DATETIME DEFAULT NOW(),
            updated_at DATETIME DEFAULT NOW() ON UPDATE NOW(),
            INDEX idx_az_account (account_id)
        )""",
    ]
    for stmt in stmts:
        try:
            db.session.execute(text(stmt))
        except Exception:
            pass
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()


def _get_location(aid: int) -> Optional[Dict]:
    try:
        row = db.session.execute(
            text("SELECT * FROM account_locations WHERE account_id=:aid LIMIT 1"),
            {"aid": aid},
        ).fetchone()
        if row:
            return dict(row._mapping)
    except Exception:
        pass
    return None


def _get_zipcodes(aid: int) -> List[str]:
    try:
        rows = db.session.execute(
            text("SELECT zipcode FROM account_zipcodes WHERE account_id=:aid ORDER BY zipcode"),
            {"aid": aid},
        ).fetchall()
        return [r[0] for r in rows]
    except Exception:
        return []


def _get_points(aid: int, limit: int = 5000) -> List[Dict]:
    try:
        rows = db.session.execute(
            text(
                "SELECT lat, lng, weight, label, occurred_at, source, city, state, zip "
                "FROM geo_points WHERE account_id=:aid AND lat IS NOT NULL AND lng IS NOT NULL "
                "ORDER BY id DESC LIMIT :lim"
            ),
            {"aid": aid, "lim": limit},
        ).fetchall()
        return [
            {
                "lat": float(r[0]),
                "lng": float(r[1]),
                "value": int(r[2] or 1),
                "label": r[3] or "",
                "ts": r[4].isoformat() if r[4] else None,
                "source": r[5] or "",
                "city": r[6] or "",
                "state": r[7] or "",
                "zip": r[8] or "",
            }
            for r in rows
        ]
    except Exception:
        current_app.logger.exception("Failed to load geo_points")
        return []


def _density_by_zip(points: List[Dict]) -> List[Dict]:
    """Aggregate points by zip and return sorted density list."""
    counter: Counter = Counter()
    meta: Dict[str, Dict] = {}
    for p in points:
        z = p.get("zip", "").strip()
        if not z:
            continue
        counter[z] += p.get("value", 1)
        if z not in meta:
            meta[z] = {"city": p.get("city", ""), "state": p.get("state", "")}
    result = []
    total = sum(counter.values()) or 1
    for z, count in counter.most_common(50):
        pct = round(count / total * 100, 1)
        result.append({
            "zip": z,
            "count": count,
            "pct": pct,
            "city": meta[z]["city"],
            "state": meta[z]["state"],
            "suggested_bid_adj": _bid_adjustment(pct),
        })
    return result


def _bid_adjustment(pct: float) -> str:
    """Suggest a Google Ads location bid modifier based on density percentage."""
    if pct >= 15:
        return "+30%"
    if pct >= 10:
        return "+20%"
    if pct >= 5:
        return "+10%"
    if pct >= 2:
        return "+5%"
    return "0%"


# ── routes ───────────────────────────────────────────────────────────────────

@maps_bp.route("/", endpoint="index")
@login_required
def index():
    aid = _account_id() or 0
    loc = _get_location(aid)
    point_count = 0
    zip_count = 0
    try:
        r = db.session.execute(
            text("SELECT COUNT(*) FROM geo_points WHERE account_id=:aid"), {"aid": aid}
        ).scalar()
        point_count = int(r or 0)
    except Exception:
        pass
    zip_count = len(_get_zipcodes(aid))
    return render_template(
        "maps/index.html",
        location=loc,
        point_count=point_count,
        zip_count=zip_count,
    )


# ── Business location ─────────────────────────────────────────────────────────

@maps_bp.route("/location", methods=["GET"], endpoint="location")
@login_required
def location():
    _ensure_geo_tables()
    aid = _account_id() or 0
    loc = _get_location(aid)
    maps_key = current_app.config.get("GOOGLE_MAPS_API_KEY", "")
    return render_template("maps/location.html", location=loc, maps_key=maps_key)


@maps_bp.route("/location/save", methods=["POST"], endpoint="location_save")
@login_required
def location_save():
    aid = _account_id() or 0
    data = request.get_json(silent=True) or {}
    lat = data.get("lat")
    lng = data.get("lng")
    address = (data.get("address") or "")[:255]
    city = (data.get("city") or "")[:128]
    state = (data.get("state") or "")[:64]
    zip_ = (data.get("zip") or "")[:16]
    place_id = (data.get("place_id") or "")[:255]
    place_name = (data.get("place_name") or "")[:255]
    maps_uri = (data.get("maps_uri") or "")[:512]
    service_radius = int(data.get("service_radius_miles") or 25)

    if lat is None or lng is None:
        return jsonify({"ok": False, "error": "lat/lng required"}), 400

    try:
        existing = db.session.execute(
            text("SELECT id FROM account_locations WHERE account_id=:aid LIMIT 1"),
            {"aid": aid},
        ).fetchone()
        if existing:
            db.session.execute(
                text(
                    "UPDATE account_locations SET address=:addr, city=:city, state=:state, zip=:zip, "
                    "lat=:lat, lng=:lng, place_id=:pid, place_name=:pname, maps_uri=:muri, "
                    "service_radius_miles=:radius, updated_at=NOW() WHERE account_id=:aid"
                ),
                {"addr": address, "city": city, "state": state, "zip": zip_,
                 "lat": float(lat), "lng": float(lng), "pid": place_id,
                 "pname": place_name, "muri": maps_uri, "radius": service_radius, "aid": aid},
            )
        else:
            db.session.execute(
                text(
                    "INSERT INTO account_locations (account_id, address, city, state, zip, lat, lng, "
                    "place_id, place_name, maps_uri, service_radius_miles) "
                    "VALUES (:aid,:addr,:city,:state,:zip,:lat,:lng,:pid,:pname,:muri,:radius)"
                ),
                {"aid": aid, "addr": address, "city": city, "state": state, "zip": zip_,
                 "lat": float(lat), "lng": float(lng), "pid": place_id,
                 "pname": place_name, "muri": maps_uri, "radius": service_radius},
            )
        db.session.commit()
        return jsonify({"ok": True})
    except Exception:
        db.session.rollback()
        current_app.logger.exception("location_save failed")
        return jsonify({"ok": False, "error": "Database error"}), 500


@maps_bp.route("/location/data", methods=["GET"], endpoint="location_data")
@login_required
def location_data():
    aid = _account_id() or 0
    loc = _get_location(aid)
    return jsonify({"ok": True, "location": loc})


# ── Heatmap ───────────────────────────────────────────────────────────────────

@maps_bp.route("/heatmap", methods=["GET"], endpoint="heatmap")
@login_required
def heatmap():
    _ensure_geo_tables()
    aid = _account_id() or 0
    loc = _get_location(aid)
    maps_key = current_app.config.get("GOOGLE_MAPS_API_KEY", "")
    # Sources for filter dropdown
    sources: List[str] = []
    try:
        rows = db.session.execute(
            text("SELECT DISTINCT source FROM geo_points WHERE account_id=:aid AND source IS NOT NULL"),
            {"aid": aid},
        ).fetchall()
        sources = [r[0] for r in rows if r[0]]
    except Exception:
        pass
    return render_template(
        "maps/heatmap.html",
        location=loc,
        sources=sources,
        maps_key=maps_key,
    )


@maps_bp.route("/api/heatmap-points", methods=["GET"], endpoint="heatmap_points_api")
@login_required
def heatmap_points_api():
    aid = _account_id() or 0
    source_filter = request.args.get("source", "")
    points = _get_points(aid)
    if source_filter:
        points = [p for p in points if p.get("source") == source_filter]
    return jsonify({"ok": True, "count": len(points), "points": points})


@maps_bp.route("/heatmap/ingest", methods=["GET", "POST"], endpoint="heatmap_ingest")
@login_required
def heatmap_ingest():
    _ensure_geo_tables()
    aid = _account_id() or 0

    if request.method == "GET":
        recent: List[Dict] = []
        try:
            rows = db.session.execute(
                text(
                    "SELECT source, name, city, state, zip, lat, lng, occurred_at "
                    "FROM geo_points WHERE account_id=:aid ORDER BY id DESC LIMIT 20"
                ),
                {"aid": aid},
            ).fetchall()
            recent = [dict(r._mapping) for r in rows]
        except Exception:
            pass
        return render_template("maps/ingest.html", recent=recent)

    f = request.files.get("file")
    if not f or not f.filename:
        flash("Choose a CSV or JSON file.", "error")
        return redirect(url_for("maps_bp.heatmap_ingest"))

    source_tag = (request.form.get("source") or "csv").strip()[:64]
    created = skipped = 0

    def _persist(lat: float, lng: float, **kw):
        nonlocal created
        db.session.execute(
            text(
                "INSERT INTO geo_points "
                "(account_id, source, name, email, phone, address, city, state, zip, "
                "lat, lng, weight, label, occurred_at) "
                "VALUES (:aid,:src,:name,:email,:phone,:addr,:city,:state,:zip,"
                ":lat,:lng,:weight,:label,:ts)"
            ),
            {
                "aid": aid, "src": source_tag,
                "name": (kw.get("name") or "")[:255] or None,
                "email": (kw.get("email") or "")[:255] or None,
                "phone": (kw.get("phone") or "")[:64] or None,
                "addr": (kw.get("address") or "")[:255] or None,
                "city": (kw.get("city") or "")[:128] or None,
                "state": (kw.get("state") or "")[:32] or None,
                "zip": (kw.get("zip") or "")[:16] or None,
                "lat": float(lat),
                "lng": float(lng),
                "weight": int(kw.get("weight") or 1),
                "label": (kw.get("label") or "")[:255] or None,
                "ts": kw.get("occurred_at"),
            },
        )
        created += 1

    def _parse_ts(val: str) -> Optional[datetime]:
        if not val:
            return None
        try:
            return datetime.fromisoformat(val)
        except Exception:
            return None

    try:
        filename = f.filename.lower()
        if filename.endswith(".csv"):
            content = f.read().decode("utf-8", errors="ignore")
            rdr = csv.DictReader(io.StringIO(content))
            for row in rdr:
                r = {k.lower().strip(): v for k, v in row.items()}
                try:
                    lat = float(r.get("lat") or r.get("latitude") or "")
                    lng = float(r.get("lng") or r.get("longitude") or "")
                except Exception:
                    skipped += 1
                    continue
                _persist(
                    lat, lng,
                    name=r.get("name") or r.get("full_name"),
                    email=r.get("email"),
                    phone=r.get("phone"),
                    address=r.get("address") or r.get("street"),
                    city=r.get("city"),
                    state=r.get("state"),
                    zip=r.get("zip") or r.get("zipcode") or r.get("postal_code"),
                    weight=r.get("weight") or 1,
                    label=r.get("label"),
                    occurred_at=_parse_ts(r.get("occurred_at") or r.get("date") or ""),
                )
        elif filename.endswith(".json"):
            data = json.loads(f.read().decode("utf-8", errors="ignore"))
            if not isinstance(data, list):
                raise ValueError("JSON must be a list of objects.")
            for item in data:
                try:
                    lat = float(item.get("lat") or item.get("latitude"))
                    lng = float(item.get("lng") or item.get("longitude"))
                except Exception:
                    skipped += 1
                    continue
                _persist(
                    lat, lng,
                    name=item.get("name"),
                    email=item.get("email"),
                    phone=item.get("phone"),
                    address=item.get("address"),
                    city=item.get("city"),
                    state=item.get("state"),
                    zip=item.get("zip") or item.get("zipcode"),
                    weight=item.get("weight") or 1,
                    label=item.get("label"),
                    occurred_at=_parse_ts(item.get("occurred_at") or item.get("date") or ""),
                )
        else:
            flash("Unsupported format — upload .csv or .json", "error")
            return redirect(url_for("maps_bp.heatmap_ingest"))

        db.session.commit()
        flash(f"Imported {created} point(s). {skipped} row(s) skipped (missing lat/lng).", "success")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Heatmap ingest failed")
        flash("Upload failed — check the file format and try again.", "error")

    return redirect(url_for("maps_bp.heatmap_ingest"))


# ── Zipcode coverage ──────────────────────────────────────────────────────────

@maps_bp.route("/zipcodes", methods=["GET"], endpoint="zipcodes")
@login_required
def zipcodes():
    _ensure_geo_tables()
    aid = _account_id() or 0
    zips = _get_zipcodes(aid)
    return render_template("maps/zipcodes.html", zipcodes=zips)


@maps_bp.route("/zipcodes", methods=["POST"], endpoint="zipcodes_save")
@login_required
def zipcodes_save():
    aid = _account_id() or 0
    raw = (request.form.get("zipcodes") or "").strip()
    parts = [p.strip() for p in raw.replace(",", " ").split() if p.strip()]
    zips = sorted({("".join(ch for ch in p if ch.isdigit()))[:5] for p in parts if len("".join(ch for ch in p if ch.isdigit())) == 5})
    try:
        db.session.execute(text("DELETE FROM account_zipcodes WHERE account_id=:aid"), {"aid": aid})
        for z in zips:
            db.session.execute(
                text("INSERT INTO account_zipcodes (account_id, zipcode) VALUES (:aid,:z)"),
                {"aid": aid, "z": z},
            )
        db.session.commit()
        flash(f"Saved {len(zips)} zip code(s).", "success")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("zipcodes_save failed")
        flash("Could not save zip codes.", "error")
    return redirect(url_for("maps_bp.zipcodes"))


@maps_bp.route("/zipcodes/map", methods=["GET"], endpoint="zipcodes_map")
@login_required
def zipcodes_map():
    aid = _account_id() or 0
    zips = _get_zipcodes(aid)
    loc = _get_location(aid)
    maps_key = current_app.config.get("GOOGLE_MAPS_API_KEY", "")
    return render_template("maps/zipcode_map.html", zipcodes=zips, location=loc, maps_key=maps_key)


@maps_bp.route("/api/zipcodes", methods=["GET"], endpoint="zipcodes_api")
@login_required
def zipcodes_api():
    aid = _account_id() or 0
    zips = _get_zipcodes(aid)
    return jsonify({"ok": True, "zipcodes": zips})


# ── Density targeting ─────────────────────────────────────────────────────────

@maps_bp.route("/density", methods=["GET"], endpoint="density")
@login_required
def density():
    aid = _account_id() or 0
    loc = _get_location(aid)
    points = _get_points(aid)
    density_data = _density_by_zip(points)
    maps_key = current_app.config.get("GOOGLE_MAPS_API_KEY", "")
    return render_template(
        "maps/density.html",
        location=loc,
        density_data=density_data,
        total_points=len(points),
        maps_key=maps_key,
    )


@maps_bp.route("/api/density", methods=["GET"], endpoint="density_api")
@login_required
def density_api():
    aid = _account_id() or 0
    points = _get_points(aid)
    return jsonify({"ok": True, "density": _density_by_zip(points), "total": len(points)})
