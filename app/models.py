from __future__ import annotations
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from .extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, unique=True, nullable=False)
    password_hash = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Area(db.Model):
    """Outdoor/structural areas: yard, garage, car."""
    __tablename__ = "areas"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    chores = db.relationship("Chore", back_populates="area", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Area {self.name}>"


class Room(db.Model):
    """Indoor rooms: kitchen, bathroom, bedroom."""
    __tablename__ = "rooms"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    chores = db.relationship("Chore", back_populates="room", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Room {self.name}>"


class ChoreType(db.Model):
    """Two-level category: group → name (e.g. Yard → Mow)."""
    __tablename__ = "chore_types"
    id = db.Column(db.Integer, primary_key=True)
    group = db.Column(db.Text, nullable=False)
    name = db.Column(db.Text, nullable=False)
    chores = db.relationship("Chore", back_populates="chore_type", lazy="dynamic")

    __table_args__ = (db.UniqueConstraint("group", "name", name="uq_choretype_group_name"),)

    def __repr__(self) -> str:
        return f"<ChoreType {self.group}/{self.name}>"


class Chore(db.Model):
    """A recurring or one-time chore definition."""
    __tablename__ = "chores"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text, nullable=False)
    type_id = db.Column(db.Integer, db.ForeignKey("chore_types.id"), nullable=True)
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"), nullable=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=True)
    recurrence_days = db.Column(db.Integer, nullable=True)  # null = one-time
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    chore_type = db.relationship("ChoreType", back_populates="chores")
    area = db.relationship("Area", back_populates="chores")
    room = db.relationship("Room", back_populates="chores")
    completions = db.relationship(
        "Completion", back_populates="chore", lazy="dynamic",
        primaryjoin="and_(Completion.chore_id==Chore.id, Completion.is_deleted==False)"
    )

    @property
    def last_completion(self):
        return self.completions.order_by(Completion.completed_at.desc()).first()

    def __repr__(self) -> str:
        return f"<Chore {self.name}>"


class Completion(db.Model):
    """A single logged completion of a chore."""
    __tablename__ = "completions"
    id = db.Column(db.Integer, primary_key=True)
    chore_id = db.Column(db.Integer, db.ForeignKey("chores.id"), nullable=False, index=True)
    completed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    notes = db.Column(db.Text, nullable=True)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=True)

    chore = db.relationship("Chore", back_populates="completions")

    def __repr__(self) -> str:
        return f"<Completion chore={self.chore_id} at={self.completed_at}>"
