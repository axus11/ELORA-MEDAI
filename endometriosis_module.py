"""Additive, read-only Endometriosis Research Library for ELORA MEDAI.

Register after `db = SQLAlchemy(app)`:
    from endometriosis_module import register_endometriosis_module
    register_endometriosis_module(app, db)

Database tables are created and seeded on first visit to /endometriosis.
No patient-level data is collected or stored by this module.
"""

from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime

from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import or_


def register_endometriosis_module(app, db):
    """Register the research library and its additive SQLAlchemy models."""

    class EndometriosisSource(db.Model):
        __tablename__ = "endometriosis_sources"

        id = db.Column(db.Integer, primary_key=True)
        source_key = db.Column(db.String(80), unique=True, nullable=False, index=True)
        title = db.Column(db.String(500), nullable=False)
        authors = db.Column(db.String(500))
        publisher = db.Column(db.String(250))
        published_on = db.Column(db.String(40))
        source_type = db.Column(db.String(80))
        doi = db.Column(db.String(150))
        url = db.Column(db.String(1000))
        origin = db.Column(db.String(40), default="web")
        verification_status = db.Column(db.String(80), default="verified_source")
        notes = db.Column(db.Text)
        added_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    class EndometriosisKnowledge(db.Model):
        __tablename__ = "endometriosis_knowledge"

        id = db.Column(db.Integer, primary_key=True)
        slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
        category = db.Column(db.String(80), nullable=False, index=True)
        title = db.Column(db.String(250), nullable=False)
        summary_en = db.Column(db.Text, nullable=False)
        detail_en = db.Column(db.Text, nullable=False)
        summary_am = db.Column(db.Text)
        source_id = db.Column(db.Integer, db.ForeignKey("endometriosis_sources.id"), nullable=False)
        review_status = db.Column(db.String(80), default="evidence_summarized_clinician_review_required")
        translation_status = db.Column(db.String(80), default="amharic_translation_pending_clinical_review")
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
        source = db.relationship("EndometriosisSource", lazy=True)

    class EndometriosisMedicationClass(db.Model):
        __tablename__ = "endometriosis_medication_classes"

        id = db.Column(db.Integer, primary_key=True)
        class_name = db.Column(db.String(200), nullable=False, unique=True)
        examples = db.Column(db.String(500))
        purpose_summary = db.Column(db.Text, nullable=False)
        safety_note = db.Column(db.Text, nullable=False)
        source_id = db.Column(db.Integer, db.ForeignKey("endometriosis_sources.id"), nullable=False)
        review_status = db.Column(db.String(80), default="class_level_reference_clinician_review_required")
        source = db.relationship("EndometriosisSource", lazy=True)

    bp = Blueprint("endometriosis_library", __name__)
    app.extensions["elora_endometriosis_models"] = {
        "source": EndometriosisSource,
        "knowledge": EndometriosisKnowledge,
        "medication_class": EndometriosisMedicationClass,
    }
    app.extensions["elora_endometriosis_initialized"] = False

    seed_path = Path(__file__).resolve().with_name("endometriosis_seed.json")

    def _seed_once():
        if app.extensions.get("elora_endometriosis_initialized"):
            return
        with app.app_context():
            db.create_all()
            if not seed_path.exists():
                app.logger.error("Endometriosis seed file missing: %s", seed_path)
                app.extensions["elora_endometriosis_initialized"] = True
                return

            with seed_path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)

            for item in payload.get("sources", []):
                existing = EndometriosisSource.query.filter_by(source_key=item["source_key"]).first()
                if existing is None:
                    db.session.add(EndometriosisSource(**item))
            db.session.flush()

            source_lookup = {
                source.source_key: source
                for source in EndometriosisSource.query.all()
            }

            for item in payload.get("knowledge", []):
                if EndometriosisKnowledge.query.filter_by(slug=item["slug"]).first() is None:
                    source = source_lookup.get(item.pop("source_key"))
                    if source:
                        db.session.add(EndometriosisKnowledge(source_id=source.id, **item))

            for item in payload.get("medication_classes", []):
                if EndometriosisMedicationClass.query.filter_by(class_name=item["class_name"]).first() is None:
                    source = source_lookup.get(item.pop("source_key"))
                    if source:
                        db.session.add(EndometriosisMedicationClass(source_id=source.id, **item))

            db.session.commit()
            app.extensions["elora_endometriosis_initialized"] = True

    def _doctor_required_page():
        if not session.get("doctor_id"):
            return redirect(url_for("login"))
        return None

    @bp.route("/endometriosis", methods=["GET"])
    def library():
        denied = _doctor_required_page()
        if denied is not None:
            return denied
        _seed_once()

        query = (request.args.get("q") or "").strip()
        category = (request.args.get("category") or "all").strip()

        topic_query = EndometriosisKnowledge.query
        if category and category != "all":
            topic_query = topic_query.filter_by(category=category)
        if query:
            like = f"%{query}%"
            topic_query = topic_query.filter(or_(
                EndometriosisKnowledge.title.ilike(like),
                EndometriosisKnowledge.summary_en.ilike(like),
                EndometriosisKnowledge.detail_en.ilike(like),
            ))

        topics = topic_query.order_by(EndometriosisKnowledge.category, EndometriosisKnowledge.title).all()
        sources = EndometriosisSource.query.order_by(EndometriosisSource.published_on.desc()).all()
        medication_classes = EndometriosisMedicationClass.query.order_by(EndometriosisMedicationClass.class_name).all()
        categories = [row[0] for row in db.session.query(EndometriosisKnowledge.category).distinct().order_by(EndometriosisKnowledge.category).all()]

        return render_template(
            "endometriosis_library.html",
            topics=topics,
            sources=sources,
            medication_classes=medication_classes,
            categories=categories,
            selected_category=category,
            search_query=query,
        )

    @bp.route("/api/endometriosis/search", methods=["GET"])
    def search_api():
        if not session.get("doctor_id"):
            return jsonify({"success": False, "error": "Authentication required."}), 401
        _seed_once()
        query = (request.args.get("q") or "").strip()
        if not query:
            return jsonify({"success": True, "results": []})
        like = f"%{query}%"
        matches = EndometriosisKnowledge.query.filter(or_(
            EndometriosisKnowledge.title.ilike(like),
            EndometriosisKnowledge.summary_en.ilike(like),
            EndometriosisKnowledge.detail_en.ilike(like),
        )).order_by(EndometriosisKnowledge.title).limit(20).all()
        return jsonify({
            "success": True,
            "results": [{
                "title": row.title,
                "category": row.category,
                "summary": row.summary_en,
                "source_title": row.source.title if row.source else None,
                "source_url": row.source.url if row.source else None,
                "review_status": row.review_status,
            } for row in matches]
        })

    app.register_blueprint(bp)
    return {
        "EndometriosisSource": EndometriosisSource,
        "EndometriosisKnowledge": EndometriosisKnowledge,
        "EndometriosisMedicationClass": EndometriosisMedicationClass,
    }
