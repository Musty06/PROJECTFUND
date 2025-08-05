from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, DateField, IntegerField, FileField, SubmitField, SelectField
from wtforms.validators import DataRequired, Optional, Length, EqualTo
from flask_wtf.file import FileAllowed
from wtforms import ValidationError

ALLOWED_IMAGES = ['jpg', 'jpeg', 'png']

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class AddUserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Add User')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField('Confirm New Password', validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('Change Password')

class ProjectForm(FlaskForm):
    project_code = StringField('Project Code', validators=[DataRequired()])
    project_title = StringField('Project Title', validators=[DataRequired()])
    date_of_allocation = DateField('Allocation Date', validators=[DataRequired()])
    date_of_completion = DateField('Completion Date', validators=[Optional()])
    delivery_period = IntegerField('Delivery Period (in months)', validators=[DataRequired()])
    project_type = StringField('Project Type', validators=[DataRequired()])
    contractor_name = StringField("Contractor’s Name", validators=[DataRequired()])
    contractor_address = TextAreaField("Contractor’s Address", validators=[DataRequired()])
    project_description = TextAreaField('Project Description', validators=[DataRequired()])
    project_funding_breakdown = TextAreaField('Project Funding Breakdown')
    starting_phase_image = FileField('Starting Phase Image', validators=[FileAllowed(ALLOWED_IMAGES, 'Images only!')])
    middle_phase_image = FileField('Middle Phase Image', validators=[FileAllowed(ALLOWED_IMAGES, 'Images only!')])
    completion_stage = FileField('Completion Stage', validators=[FileAllowed(ALLOWED_IMAGES, 'Images only!')])
    submit = SubmitField('Submit')

class SearchForm(FlaskForm):
    criteria = SelectField('Search Field', choices=[
        ('project_code', 'Project Code'),
        ('project_title', 'Project Title'),
        ('project_type', 'Project Type'),
        ('contractor_name', 'Contractor Name'),
        ('contractor_address', 'Contractor Address'),
        ('project_description', 'Project Description'),
        ('project_funding_breakdown', 'Funding Breakdown'),
        ('delivery_period', 'Delivery Period (in months)'),
        ('date_of_allocation', 'Allocation Date'),
        ('date_of_completion', 'Completion Date'),
    ])
    keyword = StringField('Keyword', validators=[Optional()])
    date_from = DateField('From', format='%Y-%m-%d', validators=[Optional()])
    date_to = DateField('To', format='%Y-%m-%d', validators=[Optional()])
    submit = SubmitField('Search')
