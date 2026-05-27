from wtforms import (
    StringField,
    SelectField,
    IntegerField,
    BooleanField,
    TextAreaField,
    SubmitField,
    DateTimeLocalField,
    PasswordField,
)
from wtforms.validators import DataRequired, Optional, NumberRange
from flask_wtf import FlaskForm


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class CSRFOnlyForm(FlaskForm):
    submit = SubmitField("Submit")


class AreaForm(FlaskForm):
    name = StringField("Area Name", validators=[DataRequired()])
    submit = SubmitField("Save")


class RoomForm(FlaskForm):
    name = StringField("Room Name", validators=[DataRequired()])
    submit = SubmitField("Save")


class ChoreTypeForm(FlaskForm):
    group = StringField("Group (e.g. Yard, Kitchen)", validators=[DataRequired()])
    name = StringField("Type Name (e.g. Mow, Deep Clean)", validators=[DataRequired()])
    submit = SubmitField("Save")


class ChoreForm(FlaskForm):
    name = StringField("Chore Name", validators=[DataRequired()])
    type_id = SelectField("Type", coerce=int, validators=[Optional()])
    area_id = SelectField("Area (optional)", coerce=int, validators=[Optional()])
    room_id = SelectField("Room (optional)", coerce=int, validators=[Optional()])
    recurrence_days = IntegerField(
        "Recurrence (days, leave blank for one-time)",
        validators=[Optional(), NumberRange(min=1)],
    )
    submit = SubmitField("Save")


class CompletionForm(FlaskForm):
    chore_id = SelectField("Chore", coerce=int, validators=[DataRequired()])
    completed_at = DateTimeLocalField(
        "Completed At", format="%Y-%m-%dT%H:%M", validators=[Optional()]
    )
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Log Completion")


class BrainDumpForm(FlaskForm):
    brain_dump_text = TextAreaField(
        "Brain Dump",
        validators=[DataRequired()],
        render_kw={
            "placeholder": "Separate chores with commas or new lines. Include frequency if known.\n\nExample: mow lawn weekly, change oil in snowblower yearly, paint garage",
            "rows": 8,
        },
    )
    submit = SubmitField("Parse Chores")


class BrainDumpDecisionsForm(FlaskForm):
    decisions_json = TextAreaField("Decisions JSON")
    submit = SubmitField("Add Approved Chores")
