from __future__ import annotations
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required
from ..extensions import db
from ..models import Chore, ChoreType, Area, Room
from ..forms import BrainDumpForm, BrainDumpDecisionsForm
from ..services.chore_parser import parse_chores_from_text, is_ai_configured

bp = Blueprint("chore_ai", __name__)


def _fuzzy_match_id(suggestions: list, model_class, name_attr: str = "name") -> int | None:
    """Case-insensitive prefix match of suggestion text against DB records."""
    for suggestion in suggestions:
        if not suggestion:
            continue
        s_lower = suggestion.lower()
        records = model_class.query.filter_by(is_active=True).all()
        for rec in records:
            if getattr(rec, name_attr, "").lower().startswith(s_lower[:4]):
                return rec.id
    return None


@bp.route("/brain-dump", methods=["GET", "POST"])
@login_required
def brain_dump():
    if not is_ai_configured():
        flash("AI not configured. Set OPENAI_API_BASE, OPENAI_API_KEY, OPENAI_MODEL_NAME in .env.", "error")
        return redirect(url_for("dashboard.index"))

    form = BrainDumpForm()
    if form.validate_on_submit():
        result = parse_chores_from_text(form.brain_dump_text.data)
        if result.get("error"):
            flash(f"AI error: {result['error']}", "error")
            return render_template("chores/brain_dump.html", form=form)

        chores = result.get("chores", [])
        if not chores:
            flash("AI returned no chores. Try rephrasing.", "warning")
            return render_template("chores/brain_dump.html", form=form)

        session["chore_suggestions"] = chores
        return redirect(url_for(".review"))

    return render_template("chores/brain_dump.html", form=form)


@bp.route("/review")
@login_required
def review():
    suggestions = session.get("chore_suggestions")
    if not suggestions:
        flash("No suggestions in session. Submit brain dump first.", "warning")
        return redirect(url_for(".brain_dump"))

    chore_types = ChoreType.query.order_by(ChoreType.group, ChoreType.name).all()
    areas = Area.query.filter_by(is_active=True).order_by(Area.name).all()
    rooms = Room.query.filter_by(is_active=True).order_by(Room.name).all()

    # Pre-resolve suggested DB IDs for each suggestion
    enriched = []
    for s in suggestions:
        area_id = _fuzzy_match_id([s.get("area_suggestion")], Area)
        room_id = _fuzzy_match_id([s.get("room_suggestion")], Room)
        # Match type by group+name
        type_id = None
        for ct in chore_types:
            if (s.get("suggested_group", "").lower() in ct.group.lower() and
                    s.get("suggested_type", "").lower() in ct.name.lower()):
                type_id = ct.id
                break
        enriched.append({**s, "resolved_area_id": area_id, "resolved_room_id": room_id, "resolved_type_id": type_id})

    form = BrainDumpDecisionsForm()
    return render_template(
        "chores/review.html",
        suggestions=enriched,
        chore_types=chore_types,
        areas=areas,
        rooms=rooms,
        form=form,
    )


@bp.route("/apply", methods=["POST"])
@login_required
def apply():
    form = BrainDumpDecisionsForm()
    if not form.validate_on_submit():
        flash("CSRF validation failed.", "error")
        return redirect(url_for(".brain_dump"))

    try:
        decisions = json.loads(form.decisions_json.data or "[]")
    except Exception:
        flash("Invalid decisions data.", "error")
        return redirect(url_for(".review"))

    created = 0
    for row in decisions:
        if not row.get("approved"):
            continue
        name = (row.get("name") or "").strip()
        if not name:
            continue

        recurrence = row.get("recurrence_days")
        type_id = row.get("type_id") or None
        area_id = row.get("area_id") or None
        room_id = row.get("room_id") or None

        chore = Chore(
            name=name,
            type_id=int(type_id) if type_id else None,
            area_id=int(area_id) if area_id else None,
            room_id=int(room_id) if room_id else None,
            recurrence_days=int(recurrence) if recurrence else None,
        )
        db.session.add(chore)
        created += 1

    db.session.commit()
    session.pop("chore_suggestions", None)
    flash(f"Created {created} chore(s).", "success")
    return redirect(url_for("completions.index"))
