from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.company import company_bp
from app.models import PlacementDrive, Application
from app.forms import DriveForm


def company_required(f):
    """Decorator to restrict access to company users only."""
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'company':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@company_bp.route('/dashboard')
@login_required
@company_required
def dashboard():
    profile = current_user.company_profile
    drives = profile.drives.order_by(PlacementDrive.created_at.desc()).all()

    # Add application counts for each drive
    drive_data = []
    for drive in drives:
        drive_data.append({
            'drive': drive,
            'app_count': drive.applications.count(),
        })

    return render_template('company/dashboard.html', profile=profile, drive_data=drive_data)


@company_bp.route('/drives/create', methods=['GET', 'POST'])
@login_required
@company_required
def create_drive():
    profile = current_user.company_profile

    if profile.approval_status != 'approved':
        flash('Your company is not yet approved. You cannot create drives.', 'warning')
        return redirect(url_for('company.dashboard'))

    if profile.is_blacklisted:
        flash('Your company has been blacklisted. Contact admin.', 'danger')
        return redirect(url_for('company.dashboard'))

    form = DriveForm()
    if form.validate_on_submit():
        drive = PlacementDrive(
            company_id=profile.id,
            job_title=form.job_title.data,
            description=form.description.data,
            location=form.location.data,
            salary_package=form.salary_package.data,
            eligibility_criteria=form.eligibility_criteria.data,
            min_cgpa=form.min_cgpa.data or 0.0,
            deadline=form.deadline.data,
            status='pending'
        )
        db.session.add(drive)
        db.session.commit()
        flash('Drive submitted for admin approval!', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/create_drive.html', form=form)


@company_bp.route('/drives/<int:id>/applications')
@login_required
@company_required
def view_applications(id):
    drive = PlacementDrive.query.get_or_404(id)

    # Ensure the drive belongs to this company
    if drive.company_id != current_user.company_profile.id:
        abort(403)

    applications = drive.applications.all()
    return render_template('company/view_applications.html', drive=drive, applications=applications)


@company_bp.route('/applications/<int:id>/update', methods=['POST'])
@login_required
@company_required
def update_application(id):
    application = Application.query.get_or_404(id)

    # Ensure the application belongs to a drive owned by this company
    if application.drive.company_id != current_user.company_profile.id:
        abort(403)

    new_status = request.form.get('status')
    if new_status in ('shortlisted', 'selected', 'rejected'):
        application.status = new_status
        db.session.commit()

        # Send WhatsApp notification for shortlisted / selected
        if new_status in ('shortlisted', 'selected'):
            from app.notifications import notify_student_shortlisted, notify_student_selected
            student = application.student
            drive = application.drive
            if new_status == 'shortlisted':
                sent = notify_student_shortlisted(student, drive)
            else:
                sent = notify_student_selected(student, drive)

            if sent:
                flash(f'Application status updated to {new_status}. WhatsApp notification sent!', 'success')
            else:
                flash(f'Application status updated to {new_status}. (WhatsApp notification could not be sent)', 'warning')
        else:
            flash(f'Application status updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'danger')

    return redirect(url_for('company.view_applications', id=application.drive_id))
