from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.admin import admin_bp
from app.models import User, CompanyProfile, StudentProfile, PlacementDrive, Application


def admin_required(f):
    """Decorator to restrict access to admin users only."""
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


# ── Dashboard ──────────────────────────────────────────────────────────

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    stats = {
        'total_students': StudentProfile.query.count(),
        'total_companies': CompanyProfile.query.count(),
        'total_drives': PlacementDrive.query.count(),
        'total_applications': Application.query.count(),
        'pending_companies': CompanyProfile.query.filter_by(approval_status='pending').count(),
        'pending_drives': PlacementDrive.query.filter_by(status='pending').count(),
    }
    return render_template('admin/dashboard.html', stats=stats)


# ── Manage Companies ──────────────────────────────────────────────────

@admin_bp.route('/companies')
@login_required
@admin_required
def companies():
    search = request.args.get('search', '')
    if search:
        companies_list = CompanyProfile.query.filter(
            CompanyProfile.company_name.ilike(f'%{search}%')
        ).all()
    else:
        companies_list = CompanyProfile.query.all()
    return render_template('admin/companies.html', companies=companies_list, search=search)


@admin_bp.route('/companies/<int:id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_company(id):
    company = CompanyProfile.query.get_or_404(id)
    company.approval_status = 'approved'
    db.session.commit()
    flash(f'{company.company_name} has been approved.', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_company(id):
    company = CompanyProfile.query.get_or_404(id)
    company.approval_status = 'rejected'
    db.session.commit()
    flash(f'{company.company_name} has been rejected.', 'warning')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_company(id):
    company = CompanyProfile.query.get_or_404(id)
    company.is_blacklisted = not company.is_blacklisted
    db.session.commit()
    status = 'blacklisted' if company.is_blacklisted else 'un-blacklisted'
    flash(f'{company.company_name} has been {status}.', 'info')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/companies/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_company(id):
    company = CompanyProfile.query.get_or_404(id)
    user = company.user
    db.session.delete(user)  # Cascades to profile, drives, applications
    db.session.commit()
    flash(f'{company.company_name} has been deleted.', 'danger')
    return redirect(url_for('admin.companies'))


# ── Manage Students ───────────────────────────────────────────────────

@admin_bp.route('/students')
@login_required
@admin_required
def students():
    search = request.args.get('search', '')
    if search:
        students_list = StudentProfile.query.filter(
            (StudentProfile.full_name.ilike(f'%{search}%')) |
            (StudentProfile.roll_number.ilike(f'%{search}%'))
        ).all()
    else:
        students_list = StudentProfile.query.all()
    return render_template('admin/students.html', students=students_list, search=search)


@admin_bp.route('/students/<int:id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_student(id):
    student = StudentProfile.query.get_or_404(id)
    student.is_blacklisted = not student.is_blacklisted
    db.session.commit()
    status = 'blacklisted' if student.is_blacklisted else 'un-blacklisted'
    flash(f'{student.full_name} has been {status}.', 'info')
    return redirect(url_for('admin.students'))


@admin_bp.route('/students/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_student(id):
    student = StudentProfile.query.get_or_404(id)
    user = student.user
    db.session.delete(user)
    db.session.commit()
    flash(f'{student.full_name} has been deleted.', 'danger')
    return redirect(url_for('admin.students'))


# ── Manage Drives ─────────────────────────────────────────────────────

@admin_bp.route('/drives')
@login_required
@admin_required
def drives():
    search = request.args.get('search', '')
    if search:
        drives_list = PlacementDrive.query.filter(
            PlacementDrive.job_title.ilike(f'%{search}%')
        ).all()
    else:
        drives_list = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives=drives_list, search=search)


@admin_bp.route('/drives/<int:id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_drive(id):
    drive = PlacementDrive.query.get_or_404(id)
    drive.status = 'approved'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" has been approved.', 'success')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drives/<int:id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_drive(id):
    drive = PlacementDrive.query.get_or_404(id)
    drive.status = 'closed'
    db.session.commit()
    flash(f'Drive "{drive.job_title}" has been rejected/closed.', 'warning')
    return redirect(url_for('admin.drives'))


# ── View Applications ─────────────────────────────────────────────────

@admin_bp.route('/applications')
@login_required
@admin_required
def applications():
    applications_list = Application.query.all()
    return render_template('admin/applications.html', applications=applications_list)
