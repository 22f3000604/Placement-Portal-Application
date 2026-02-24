from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.auth import auth_bp
from app.models import User, StudentProfile, CompanyProfile
from app.forms import LoginForm, StudentRegisterForm, CompanyRegisterForm


@auth_bp.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if not user or not check_password_hash(user.password_hash, form.password.data):
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth.login'))

        if not user.is_active:
            flash('Your account has been deactivated. Contact admin.', 'danger')
            return redirect(url_for('auth.login'))

        # Check company approval / blacklist
        if user.role == 'company':
            profile = user.company_profile
            if profile and profile.is_blacklisted:
                flash('Your company has been blacklisted. Contact admin.', 'danger')
                return redirect(url_for('auth.login'))
            if profile and profile.approval_status != 'approved':
                flash('Your company registration is pending admin approval.', 'warning')
                return redirect(url_for('auth.login'))

        # Check student blacklist
        if user.role == 'student':
            profile = user.student_profile
            if profile and profile.is_blacklisted:
                flash('Your account has been blacklisted. Contact admin.', 'danger')
                return redirect(url_for('auth.login'))

        login_user(user)
        flash(f'Welcome back!', 'success')

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)

        if user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif user.role == 'company':
            return redirect(url_for('company.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))

    return render_template('auth/login.html', form=form)


@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if current_user.is_authenticated:
        return redirect(url_for('auth.index'))

    form = StudentRegisterForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data),
            role='student'
        )
        db.session.add(user)
        db.session.flush()  # Get user.id before creating profile

        profile = StudentProfile(
            user_id=user.id,
            full_name=form.full_name.data,
            roll_number=form.roll_number.data,
            branch=form.branch.data,
            cgpa=form.cgpa.data,
            phone=form.phone.data
        )
        db.session.add(profile)
        db.session.commit()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_student.html', form=form)


@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if current_user.is_authenticated:
        return redirect(url_for('auth.index'))

    form = CompanyRegisterForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data),
            role='company'
        )
        db.session.add(user)
        db.session.flush()

        profile = CompanyProfile(
            user_id=user.id,
            company_name=form.company_name.data,
            industry=form.industry.data,
            website=form.website.data,
            hr_name=form.hr_name.data,
            hr_phone=form.hr_phone.data,
            description=form.description.data,
            approval_status='pending'
        )
        db.session.add(profile)
        db.session.commit()

        flash('Registration successful! Please wait for admin approval before logging in.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_company.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
