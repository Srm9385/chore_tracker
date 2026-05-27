from __future__ import annotations
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from ..extensions import db
from ..models import Chore, Completion
from ..forms import CompletionForm, CSRFOnlyForm

bp = Blueprint("completions", __name__)


@bp.route("/")
@login_required
def index():
    chores = Chore.query.filter_by(is_active=True).order_by(Chore.name).all()
    recent = (
        Completion.query
        .filter_by(is_deleted=False)
        .order_by(Completion.completed_at.desc())
        .limit(50)
        .all()
    )
    form = CompletionForm()
    form.chore_id.choices = [(c.id, c.name) for c in chores]
    return render_template("completions/index.html", chores=chores, recent=recent, form=form)


@bp.route("/log", methods=["POST"])
@login_required
def log():
    chores = Chore.query.filter_by(is_active=True).order_by(Chore.name).all()
    form = CompletionForm()
    form.chore_id.choices = [(c.id, c.name) for c in chores]

    if form.validate_on_submit():
        completed_at = form.completed_at.data or datetime.utcnow()
        completion = Completion(
            chore_id=form.chore_id.data,
            completed_at=completed_at,
            notes=form.notes.data or None,
        )
        db.session.add(completion)
        db.session.commit()
        flash("Completion logged.", "success")
    else:
        flash("Invalid form data.", "error")
    return redirect(url_for(".index"))


@bp.route("/<int:completion_id>/delete", methods=["POST"])
@login_required
def delete(completion_id):
    form = CSRFOnlyForm()
    if form.validate_on_submit():
        c = Completion.query.get_or_404(completion_id)
        c.is_deleted = True
        c.deleted_at = datetime.utcnow()
        db.session.commit()
        flash("Completion removed.", "success")
    return redirect(url_for(".index"))
