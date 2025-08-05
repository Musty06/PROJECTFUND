# app.py
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from datetime import datetime
import os
import dateutil.parser

from datetime import timedelta


# Only needed external utilities
from forms import LoginForm, AddUserForm, ChangePasswordForm, ProjectForm, SearchForm
from utils import save_and_compress, allowed_file  # assuming utils.py is present in your project directory

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/projectdb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # Max 5MB
#WIll timeout after 3 minutes
app.permanent_session_lifetime = timedelta(minutes=3)

@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(error):
    return "File too large. Maximum allowed size is 5MB.", 413

@app.template_filter('strftime')
def _strftime(value, fmt='%d %b %Y'):
    # If it's a string, parse to datetime
    if isinstance(value, str):
        try:
            value = dateutil.parser.parse(value)
        except Exception:
            return value
    return value.strftime(fmt) if value else ''

# Create upload folder if not exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Models
from flask_login import UserMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.Enum('admin', 'user'), nullable=False)
    active = db.Column(db.Boolean, default=True)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_code = db.Column(db.String(100), unique=True, nullable=False)
    project_title = db.Column(db.String(255), nullable=False)
    date_of_allocation = db.Column(db.Date, nullable=False)
    date_of_completion = db.Column(db.Date)
    delivery_period = db.Column(db.Integer)
    project_type = db.Column(db.String(100), nullable=False)
    contractor_name = db.Column(db.String(255), nullable=False)
    contractor_address = db.Column(db.Text, nullable=False)
    project_description = db.Column(db.Text, nullable=False)
    project_funding_breakdown = db.Column(db.Text)
    starting_phase_image = db.Column(db.String(255))
    middle_phase_image = db.Column(db.String(255))
    completion_stage = db.Column(db.String(255))

# Routes
@app.route('/', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            if not user.active:
                flash("User account is deactivated", 'danger')
                return redirect(url_for('login'))
            login_user(user)
            session.permanent = True  # ✅ This must be here
            return redirect(url_for('dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html', form=form)

@app.route('/dashboard')
@login_required
def dashboard():
    page = request.args.get('page', 1, type=int)
    per_page = 25
    projects = Project.query.paginate(page=page, per_page=per_page)
    return render_template('dashboard.html', projects=projects)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/add_user', methods=['GET', 'POST'])
@login_required
def add_user():
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))
    form = AddUserForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, password_hash=hashed_pw, role='user', active=True)
        db.session.add(new_user)
        db.session.commit()
        flash('User added successfully', 'success')
        return redirect(url_for('add_user'))
    return render_template('add_user.html', form=form)

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, form.current_password.data):
            flash("Current password is incorrect.", 'danger')
            return redirect(url_for('change_password'))

        current_user.password_hash = generate_password_hash(form.new_password.data)
        db.session.commit()
        flash("Password updated successfully", 'success')
        return redirect(url_for('dashboard'))
    return render_template('change_password.html', form=form)

@app.route('/add_project', methods=['GET', 'POST'])
@login_required
def add_project():
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))

    form = ProjectForm()
    if form.validate_on_submit():

        # Check for duplicate project code before proceeding
        if Project.query.filter_by(project_code=form.project_code.data).first():
            flash("Project code already exists", "danger")
            return redirect(url_for('add_project'))

        def save_image(file):
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                return save_and_compress(file, filename, app.config['UPLOAD_FOLDER'])
            return None

        starting_img = save_image(form.starting_phase_image.data)
        middle_img = save_image(form.middle_phase_image.data)
        completion_img = save_image(form.completion_stage.data)

        if form.date_of_allocation.data and form.date_of_completion.data:
            delta = form.date_of_completion.data - form.date_of_allocation.data
            delivery_period = round(delta.days / 30, 1)
        else:
            delivery_period = None

        new_project = Project(
            project_code=form.project_code.data,
            project_title=form.project_title.data,
            date_of_allocation=form.date_of_allocation.data,
            date_of_completion=form.date_of_completion.data,
            delivery_period=delivery_period,
            project_type=form.project_type.data,
            contractor_name=form.contractor_name.data,
            contractor_address=form.contractor_address.data,
            project_description=form.project_description.data,
            project_funding_breakdown=form.project_funding_breakdown.data,
            starting_phase_image=starting_img,
            middle_phase_image=middle_img,
            completion_stage=completion_img
        )
        db.session.add(new_project)
        db.session.commit()
        flash("Project added successfully", 'success')
        return redirect(url_for('dashboard'))

    return render_template('add_project.html', form=form)

@app.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    form = SearchForm()
    results = []
    pagination = None

    keyword_required_fields = [
        'project_code',
        'project_title',
        'delivery_period',
        'project_type',
        'contractor_name',
        'contractor_address',
        'project_description',
        'project_funding_breakdown'
    ]

    date_fields = ['date_of_allocation', 'date_of_completion']

    if request.method == 'POST' and form.validate_on_submit():
        # Redirect GET with parameters to enable pagination and clean URL
        return redirect(url_for(
            'search',
            criteria=form.criteria.data,
            keyword=form.keyword.data,
            date_from=form.date_from.data.strftime('%Y-%m-%d') if form.date_from.data else '',
            date_to=form.date_to.data.strftime('%Y-%m-%d') if form.date_to.data else ''
        ))

    # Handle GET for pagination and loading
    crit = request.args.get('criteria')
    kw = request.args.get('keyword', '').strip()
    df = request.args.get('date_from')
    dt = request.args.get('date_to')

    # Pre-fill the form fields
    form.criteria.data = crit
    form.keyword.data = kw
    form.date_from.data = datetime.strptime(df, '%Y-%m-%d') if df else None
    form.date_to.data = datetime.strptime(dt, '%Y-%m-%d') if dt else None

    if crit and hasattr(Project, crit):
        field = getattr(Project, crit)
        query = Project.query

        if crit in date_fields:
            if df and dt:
                query = query.filter(field.between(form.date_from.data, form.date_to.data))
                if kw:
                    query = query.filter(Project.project_title.ilike(f"%{kw}%"))
            elif kw:
                query = query.filter(field.ilike(f"%{kw}%"))
            else:
                flash("Please provide a keyword or date range for search.", "warning")
                return render_template('search.html', form=form)

        elif crit in keyword_required_fields:
            if not kw:
                flash(f"Keyword is required for '{crit.replace('_', ' ').title()}'", "warning")
                return render_template('search.html', form=form)

            if crit == 'delivery_period':
                try:
                    kw_int = int(kw)
                    query = query.filter(field == kw_int)
                except ValueError:
                    flash("Delivery period must be a number.", "warning")
                    return render_template('search.html', form=form)
            else:
                query = query.filter(field.ilike(f"%{kw}%"))

        else:
            flash("Invalid search field.", "danger")
            return render_template('search.html', form=form)

        page = request.args.get('page', 1, type=int)
        pagination = query.paginate(page=page, per_page=10, error_out=False)
        results = pagination.items

        if not results:
            flash("No matching projects found.", "info")

    return render_template('search.html', form=form, results=results, pagination=pagination)

@app.route('/manage_users')
@login_required
def manage_users():
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))

    users = User.query.all()
    return render_template('manage_users.html', users=users)

@app.route('/toggle_user/<int:user_id>')
@login_required
def toggle_user(user_id):
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))

    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash("Cannot deactivate the system admin.", 'danger')
        return redirect(url_for('manage_users'))

    user.active = not user.active
    db.session.commit()
    status = 'activated' if user.active else 'deactivated'
    flash(f'User {user.username} has been {status}.', 'info')
    return redirect(url_for('manage_users'))

@app.route('/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))

    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash("Cannot delete the system admin.", 'danger')
        return redirect(url_for('manage_users'))

    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} deleted successfully.', 'success')
    return redirect(url_for('manage_users'))

@app.route('/delete_project/<int:project_id>')
@login_required
def delete_project(project_id):
    if current_user.role != 'admin':
        flash("Unauthorized", 'danger')
        return redirect(url_for('dashboard'))

    project = Project.query.get_or_404(project_id)

    # List of image fields to delete
    image_fields = [
        project.starting_phase_image,
        project.middle_phase_image,
        project.completion_stage
    ]

    # Delete each image if it exists
    for image in image_fields:
        if image:
            path = os.path.join(app.config['UPLOAD_FOLDER'], image)
            if os.path.exists(path):
                os.remove(path)

    db.session.delete(project)
    db.session.commit()

    flash("Project deleted successfully.", 'success')
    return redirect(url_for('dashboard'))


@app.route('/edit_project/<int:project_id>', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)
    form = ProjectForm(obj=project)

    if form.validate_on_submit():
        # Avoid duplicate project codes
        existing = Project.query.filter(
            (Project.project_code == form.project_code.data) &
            (Project.id != project.id)
        ).first()
        if existing:
            flash("Project code already exists", "danger")
            return redirect(url_for('edit_project', project_id=project.id))

        # Update attributes
        project.project_code = form.project_code.data
        project.project_title = form.project_title.data
        project.date_of_allocation = form.date_of_allocation.data
        project.date_of_completion = form.date_of_completion.data
        if form.date_of_allocation.data and form.date_of_completion.data:
            delta = form.date_of_completion.data - form.date_of_allocation.data
            project.delivery_period = round(delta.days / 30, 1) + 0
        project.project_type = form.project_type.data
        project.contractor_name = form.contractor_name.data
        project.contractor_address = form.contractor_address.data
        project.project_description = form.project_description.data
        project.project_funding_breakdown = form.project_funding_breakdown.data

        # Handle image uploads with old image cleanup
        def save_image(field_name):
            file = request.files.get(field_name)
            if file and allowed_file(file.filename):
                # Delete old image
                old_image = getattr(project, field_name)
                if old_image:
                    path = os.path.join(app.config['UPLOAD_FOLDER'], old_image)
                    if os.path.exists(path):
                        os.remove(path)
                # Save new image
                filename = secure_filename(file.filename)
                return save_and_compress(file, filename, app.config['UPLOAD_FOLDER'])
            return None

        for img_field in ['starting_phase_image', 'middle_phase_image', 'completion_stage']:
            new_img = save_image(img_field)
            if new_img:
                setattr(project, img_field, new_img)

        db.session.commit()
        flash("Project updated successfully", "success")
        return redirect(url_for('dashboard'))

    return render_template('edit_project.html', form=form, project=project)

@app.route('/view_project/<int:project_id>')
@login_required
def view_project(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template('view_project.html', project=project)

if __name__ == '__main__':
    app.run(debug=True)
