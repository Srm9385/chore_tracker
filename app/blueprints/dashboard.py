from __future__ import annotations
from collections import defaultdict
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required
from sqlalchemy import func
from ..extensions import db
from ..models import Chore, Completion, ChoreType, Area, Room

bp = Blueprint("dashboard", __name__)


def _parse_date(s: str | None, default: date) -> date:
    if not s:
        return default
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return default


def _overdue_count() -> int:
    today = date.today()
    overdue = 0
    for chore in Chore.query.filter_by(is_active=True).all():
        if not chore.recurrence_days:
            continue
        last = chore.last_completion
        if last is None:
            overdue += 1
        else:
            due = last.completed_at.date() + timedelta(days=chore.recurrence_days)
            if due < today:
                overdue += 1
    return overdue


@bp.route("/")
@login_required
def index():
    total_chores = Chore.query.filter_by(is_active=True).count()
    overdue = _overdue_count()
    today = date.today()
    month_start = today.replace(day=1)
    completions_this_month = (
        Completion.query
        .filter(
            Completion.is_deleted == False,
            Completion.completed_at >= datetime.combine(month_start, datetime.min.time()),
        )
        .count()
    )
    recent_completions = (
        Completion.query
        .filter_by(is_deleted=False)
        .order_by(Completion.completed_at.desc())
        .limit(10)
        .all()
    )
    filter_options = {
        "types": [f"{ct.group} / {ct.name}" for ct in ChoreType.query.order_by(ChoreType.group, ChoreType.name).all()],
        "areas": [a.name for a in Area.query.filter_by(is_active=True).order_by(Area.name).all()],
        "rooms": [r.name for r in Room.query.filter_by(is_active=True).order_by(Room.name).all()],
    }
    return render_template(
        "dashboard/index.html",
        total_chores=total_chores,
        overdue=overdue,
        completions_this_month=completions_this_month,
        recent_completions=recent_completions,
        filter_options=filter_options,
    )


@bp.route("/completions-over-time")
@login_required
def completions_over_time():
    """JSON: completion count per day/week/month. Mirrors spending-over-time shape."""
    start = _parse_date(request.args.get("start_date"), date.today() - timedelta(days=30))
    end = _parse_date(request.args.get("end_date"), date.today())
    granularity = request.args.get("granularity", "day")
    filter_type = request.args.get("filter_type")
    filter_value = request.args.get("filter_value")

    query = (
        db.session.query(
            func.date_trunc(granularity, Completion.completed_at).label("period"),
            func.count(Completion.id).label("cnt"),
        )
        .filter(
            Completion.is_deleted == False,
            Completion.completed_at >= datetime.combine(start, datetime.min.time()),
            Completion.completed_at <= datetime.combine(end, datetime.max.time()),
        )
    )

    if filter_type == "area" and filter_value:
        query = query.join(Chore).join(Area).filter(Area.name == filter_value)
    elif filter_type == "room" and filter_value:
        query = query.join(Chore).join(Room).filter(Room.name == filter_value)
    elif filter_type == "type" and filter_value:
        query = query.join(Chore).join(ChoreType).filter(
            func.concat(ChoreType.group, " / ", ChoreType.name) == filter_value
        )

    rows = query.group_by("period").order_by("period").all()
    count_map = {row.period.date(): row.cnt for row in rows}

    chart_data = []
    cur = start
    while cur <= end:
        if granularity == "week":
            period_start = cur - timedelta(days=cur.weekday())
            next_cur = cur + timedelta(weeks=1)
        elif granularity == "month":
            period_start = cur.replace(day=1)
            next_cur = (cur.replace(day=28) + timedelta(days=4)).replace(day=1)
        else:
            period_start = cur
            next_cur = cur + timedelta(days=1)
        chart_data.append({"x": cur.isoformat(), "y": count_map.get(period_start, 0)})
        cur = next_cur

    return jsonify(chart_data)


@bp.route("/completed-vs-overdue")
@login_required
def completed_vs_overdue():
    """JSON: monthly completed count vs overdue count."""
    start = _parse_date(
        request.args.get("start_date"),
        (date.today().replace(day=1) - timedelta(days=365)).replace(day=1),
    )
    end = _parse_date(request.args.get("end_date"), date.today())

    monthly = (
        db.session.query(
            func.date_trunc("month", Completion.completed_at).label("month"),
            func.count(Completion.id).label("cnt"),
        )
        .filter(
            Completion.is_deleted == False,
            Completion.completed_at >= datetime.combine(start, datetime.min.time()),
            Completion.completed_at <= datetime.combine(end, datetime.max.time()),
        )
        .group_by("month")
        .order_by("month")
        .all()
    )

    labels = [row.month.strftime("%Y-%m") for row in monthly]
    completed_data = [row.cnt for row in monthly]

    return jsonify(labels=labels, completed_data=completed_data)


@bp.route("/completions-by-type")
@login_required
def completions_by_type():
    """JSON: completion counts grouped by chore type, area, or room."""
    start = _parse_date(request.args.get("start_date"), date.today() - timedelta(days=90))
    end = _parse_date(request.args.get("end_date"), date.today())
    group_by = request.args.get("group_by", "type")

    date_filter = [
        Completion.is_deleted == False,
        Completion.completed_at >= datetime.combine(start, datetime.min.time()),
        Completion.completed_at <= datetime.combine(end, datetime.max.time()),
    ]

    if group_by == "area":
        rows = (
            db.session.query(
                Area.name.label("label"),
                func.count(Completion.id).label("cnt"),
            )
            .join(Chore, Completion.chore_id == Chore.id)
            .join(Area, Chore.area_id == Area.id)
            .filter(*date_filter)
            .group_by(Area.name)
            .order_by(func.count(Completion.id).desc())
            .all()
        )
    elif group_by == "room":
        rows = (
            db.session.query(
                Room.name.label("label"),
                func.count(Completion.id).label("cnt"),
            )
            .join(Chore, Completion.chore_id == Chore.id)
            .join(Room, Chore.room_id == Room.id)
            .filter(*date_filter)
            .group_by(Room.name)
            .order_by(func.count(Completion.id).desc())
            .all()
        )
    else:
        rows = (
            db.session.query(
                (ChoreType.group + " / " + ChoreType.name).label("label"),
                func.count(Completion.id).label("cnt"),
            )
            .join(Chore, Completion.chore_id == Chore.id)
            .join(ChoreType, Chore.type_id == ChoreType.id)
            .filter(*date_filter)
            .group_by(ChoreType.group, ChoreType.name)
            .order_by(func.count(Completion.id).desc())
            .all()
        )

    return jsonify(labels=[r.label for r in rows], data=[r.cnt for r in rows])
