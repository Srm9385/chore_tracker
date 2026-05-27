from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy.exc import IntegrityError
from flask_login import login_required
from ..extensions import db
from ..models import Area, Room, ChoreType, Chore, Completion
from ..forms import AreaForm, RoomForm, ChoreTypeForm, ChoreForm, CSRFOnlyForm

bp = Blueprint("admin", __name__)


# ── Areas ────────────────────────────────────────────────────────────────────

@bp.route("/areas", methods=["GET", "POST"])
@login_required
def areas():
    form = AreaForm()
    csrf_form = CSRFOnlyForm()
    if form.validate_on_submit():
        area = Area(name=form.name.data)
        db.session.add(area)
        try:
            db.session.commit()
            flash(f"Area '{area.name}' created.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("Area name already exists.", "error")
        return redirect(url_for(".areas"))
    all_areas = Area.query.order_by(Area.name).all()
    return render_template("admin/areas.html", form=form, areas=all_areas, csrf_form=csrf_form)


@bp.route("/area/<int:area_id>/edit", methods=["GET", "POST"])
@login_required
def area_edit(area_id):
    area = Area.query.get_or_404(area_id)
    form = AreaForm(obj=area)
    if form.validate_on_submit():
        area.name = form.name.data
        db.session.commit()
        flash("Area updated.", "success")
        return redirect(url_for(".areas"))
    return render_template("admin/area_edit.html", form=form, area=area)


@bp.route("/area/<int:area_id>/toggle_active", methods=["POST"])
@login_required
def area_toggle_active(area_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        area = Area.query.get_or_404(area_id)
        area.is_active = not area.is_active
        db.session.commit()
        flash(f"Area '{area.name}' {'activated' if area.is_active else 'deactivated'}.", "success")
    return redirect(url_for(".areas"))


@bp.route("/area/<int:area_id>/delete", methods=["POST"])
@login_required
def area_delete(area_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        area = Area.query.get_or_404(area_id)
        if area.chores.count():
            flash(f"Cannot delete '{area.name}' — chores reference it.", "error")
        else:
            db.session.delete(area)
            db.session.commit()
            flash(f"Area '{area.name}' deleted.", "success")
    return redirect(url_for(".areas"))


# ── Rooms ─────────────────────────────────────────────────────────────────────

@bp.route("/rooms", methods=["GET", "POST"])
@login_required
def rooms():
    form = RoomForm()
    csrf_form = CSRFOnlyForm()
    if form.validate_on_submit():
        room = Room(name=form.name.data)
        db.session.add(room)
        try:
            db.session.commit()
            flash(f"Room '{room.name}' created.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("Room name already exists.", "error")
        return redirect(url_for(".rooms"))
    all_rooms = Room.query.order_by(Room.name).all()
    return render_template("admin/rooms.html", form=form, rooms=all_rooms, csrf_form=csrf_form)


@bp.route("/room/<int:room_id>/edit", methods=["GET", "POST"])
@login_required
def room_edit(room_id):
    room = Room.query.get_or_404(room_id)
    form = RoomForm(obj=room)
    if form.validate_on_submit():
        room.name = form.name.data
        db.session.commit()
        flash("Room updated.", "success")
        return redirect(url_for(".rooms"))
    return render_template("admin/room_edit.html", form=form, room=room)


@bp.route("/room/<int:room_id>/toggle_active", methods=["POST"])
@login_required
def room_toggle_active(room_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        room = Room.query.get_or_404(room_id)
        room.is_active = not room.is_active
        db.session.commit()
        flash(f"Room '{room.name}' {'activated' if room.is_active else 'deactivated'}.", "success")
    return redirect(url_for(".rooms"))


@bp.route("/room/<int:room_id>/delete", methods=["POST"])
@login_required
def room_delete(room_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        room = Room.query.get_or_404(room_id)
        if room.chores.count():
            flash(f"Cannot delete '{room.name}' — chores reference it.", "error")
        else:
            db.session.delete(room)
            db.session.commit()
            flash(f"Room '{room.name}' deleted.", "success")
    return redirect(url_for(".rooms"))


# ── ChoreTypes ────────────────────────────────────────────────────────────────

@bp.route("/chore-types", methods=["GET", "POST"])
@login_required
def chore_types():
    form = ChoreTypeForm()
    csrf_form = CSRFOnlyForm()
    if form.validate_on_submit():
        ct = ChoreType(group=form.group.data, name=form.name.data)
        db.session.add(ct)
        try:
            db.session.commit()
            flash(f"Chore type '{ct.group}/{ct.name}' created.", "success")
        except IntegrityError:
            db.session.rollback()
            flash("That group/name combination already exists.", "error")
        return redirect(url_for(".chore_types"))
    all_types = ChoreType.query.order_by(ChoreType.group, ChoreType.name).all()
    return render_template("admin/chore_types.html", form=form, chore_types=all_types, csrf_form=csrf_form)


@bp.route("/chore-type/<int:type_id>/edit", methods=["GET", "POST"])
@login_required
def chore_type_edit(type_id):
    ct = ChoreType.query.get_or_404(type_id)
    form = ChoreTypeForm(obj=ct)
    if form.validate_on_submit():
        ct.group = form.group.data
        ct.name = form.name.data
        db.session.commit()
        flash("Chore type updated.", "success")
        return redirect(url_for(".chore_types"))
    return render_template("admin/chore_type_edit.html", form=form, chore_type=ct)


@bp.route("/chore-type/<int:type_id>/delete", methods=["POST"])
@login_required
def chore_type_delete(type_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        ct = ChoreType.query.get_or_404(type_id)
        if ct.chores.count():
            flash(f"Cannot delete '{ct.name}' — chores reference it.", "error")
        else:
            db.session.delete(ct)
            db.session.commit()
            flash(f"Chore type '{ct.name}' deleted.", "success")
    return redirect(url_for(".chore_types"))


# ── Chores ────────────────────────────────────────────────────────────────────

def _chore_form_choices(form):
    form.type_id.choices = [(0, "— None —")] + [
        (ct.id, f"{ct.group} / {ct.name}")
        for ct in ChoreType.query.order_by(ChoreType.group, ChoreType.name).all()
    ]
    form.area_id.choices = [(0, "— None —")] + [
        (a.id, a.name) for a in Area.query.filter_by(is_active=True).order_by(Area.name).all()
    ]
    form.room_id.choices = [(0, "— None —")] + [
        (r.id, r.name) for r in Room.query.filter_by(is_active=True).order_by(Room.name).all()
    ]


@bp.route("/chores", methods=["GET", "POST"])
@login_required
def chores():
    form = ChoreForm()
    _chore_form_choices(form)
    csrf_form = CSRFOnlyForm()
    if form.validate_on_submit():
        chore = Chore(
            name=form.name.data,
            type_id=form.type_id.data or None,
            area_id=form.area_id.data or None,
            room_id=form.room_id.data or None,
            recurrence_days=form.recurrence_days.data or None,
        )
        db.session.add(chore)
        db.session.commit()
        flash(f"Chore '{chore.name}' created.", "success")
        return redirect(url_for(".chores"))
    all_chores = Chore.query.order_by(Chore.name).all()
    return render_template("admin/chores.html", form=form, chores=all_chores, csrf_form=csrf_form)


@bp.route("/chore/<int:chore_id>/edit", methods=["GET", "POST"])
@login_required
def chore_edit(chore_id):
    chore = Chore.query.get_or_404(chore_id)
    form = ChoreForm(obj=chore)
    _chore_form_choices(form)
    if form.validate_on_submit():
        chore.name = form.name.data
        chore.type_id = form.type_id.data or None
        chore.area_id = form.area_id.data or None
        chore.room_id = form.room_id.data or None
        chore.recurrence_days = form.recurrence_days.data or None
        db.session.commit()
        flash("Chore updated.", "success")
        return redirect(url_for(".chores"))
    return render_template("admin/chore_edit.html", form=form, chore=chore)


@bp.route("/chore/<int:chore_id>/toggle_active", methods=["POST"])
@login_required
def chore_toggle_active(chore_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        chore = Chore.query.get_or_404(chore_id)
        chore.is_active = not chore.is_active
        db.session.commit()
        flash(f"Chore '{chore.name}' {'activated' if chore.is_active else 'deactivated'}.", "success")
    return redirect(url_for(".chores"))


@bp.route("/chore/<int:chore_id>/delete", methods=["POST"])
@login_required
def chore_delete(chore_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        chore = Chore.query.get_or_404(chore_id)
        Completion.query.filter_by(chore_id=chore.id).delete()
        db.session.delete(chore)
        db.session.commit()
        flash(f"Chore '{chore.name}' deleted.", "success")
    return redirect(url_for(".chores"))


@bp.route("/")
@login_required
def index():
    return render_template(
        "admin/index.html",
        area_count=Area.query.count(),
        room_count=Room.query.count(),
        type_count=ChoreType.query.count(),
        chore_count=Chore.query.filter_by(is_active=True).count(),
    )
