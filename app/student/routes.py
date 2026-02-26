import os
from datetime import date
from flask import render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.student import student_bp
from app.models import PlacementDrive, Application
from app.forms import StudentProfileForm, ApplicationForm


def student_required(f):
    """Decorator to restrict access to student users only."""
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    profile = current_user.student_profile

    # Approved drives with deadline in the future
    available_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.deadline >= date.today()
    ).order_by(PlacementDrive.deadline.asc()).all()

    # Student's applications
    my_applications = profile.applications.all()
    applied_drive_ids = {app.drive_id for app in my_applications}

    # Create forms for each drive (needed for CSRF and file upload)
    drive_forms = {drive.id: ApplicationForm() for drive in available_drives if drive.id not in applied_drive_ids}

    return render_template('student/dashboard.html',
                           profile=profile,
                           drives=available_drives,
                           my_applications=my_applications,
                           applied_drive_ids=applied_drive_ids,
                           drive_forms=drive_forms)


@student_bp.route('/drives')
@login_required
@student_required
def drives():
    profile = current_user.student_profile

    available_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.deadline >= date.today()
    ).order_by(PlacementDrive.deadline.asc()).all()

    applied_drive_ids = {app.drive_id for app in profile.applications.all()}

    # Create forms for each drive (needed for CSRF and file upload)
    drive_forms = {drive.id: ApplicationForm() for drive in available_drives if drive.id not in applied_drive_ids}

    return render_template('student/drives.html',
                           drives=available_drives,
                           applied_drive_ids=applied_drive_ids,
                           profile=profile,
                           drive_forms=drive_forms)


@student_bp.route('/drives/<int:id>/apply', methods=['POST'])
@login_required
@student_required
def apply_drive(id):
    profile = current_user.student_profile
    drive = PlacementDrive.query.get_or_404(id)

    if profile.is_blacklisted:
        flash('Your account is blacklisted. Contact admin.', 'danger')
        return redirect(url_for('student.dashboard'))

    if drive.status != 'approved':
        flash('This drive is not accepting applications.', 'warning')
        return redirect(url_for('student.dashboard'))

    if drive.deadline < date.today():
        flash('The application deadline has passed.', 'warning')
        return redirect(url_for('student.dashboard'))

    if profile.cgpa < drive.min_cgpa:
        flash(f'You need a minimum CGPA of {drive.min_cgpa} to apply.', 'warning')
        return redirect(url_for('student.dashboard'))

    # Check for duplicate application
    existing = Application.query.filter_by(student_id=profile.id, drive_id=drive.id).first()
    if existing:
        flash('You have already applied to this drive.', 'info')
        return redirect(url_for('student.dashboard'))

    form = ApplicationForm()

    # Validate form (resume is required)
    if not form.validate_on_submit():
        flash('Please attach your resume (PDF/DOC/DOCX) to apply.', 'danger')
        return redirect(url_for('student.dashboard'))

    # Handle resume upload
    file = form.resume.data
    filename = secure_filename(f"{profile.roll_number}_drive{drive.id}_{file.filename}")
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, filename))

    application = Application(
        student_id=profile.id,
        drive_id=drive.id,
        status='applied',
        resume_path=filename
    )
    db.session.add(application)
    db.session.commit()
    flash(f'Successfully applied to "{drive.job_title}"!', 'success')
    return redirect(url_for('student.dashboard'))


@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@student_required
def profile():
    profile = current_user.student_profile
    form = StudentProfileForm(obj=profile)

    if form.validate_on_submit():
        profile.full_name = form.full_name.data
        profile.phone = form.phone.data
        profile.branch = form.branch.data
        profile.cgpa = form.cgpa.data

        # Handle resume upload
        if form.resume.data:
            file = form.resume.data
            filename = secure_filename(f"{profile.roll_number}_{file.filename}")
            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            profile.resume_path = filename

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', form=form, profile=profile)
