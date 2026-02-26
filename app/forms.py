from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, FloatField, TextAreaField, DateField, SelectField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, EqualTo, ValidationError
from app.models import User


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log In')


class StudentRegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    roll_number = StringField('Roll Number', validators=[DataRequired(), Length(max=30)])
    branch = SelectField('Branch', choices=[
        ('', 'Select Branch'),
        ('Computer Science', 'Computer Science'),
        ('Information Technology', 'Information Technology'),
        ('Electronics', 'Electronics'),
        ('Electrical', 'Electrical'),
        ('Mechanical', 'Mechanical'),
        ('Civil', 'Civil'),
        ('Chemical', 'Chemical'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    cgpa = FloatField('CGPA', validators=[DataRequired(), NumberRange(min=0.0, max=10.0)])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=20)])
    submit = SubmitField('Register')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('This email is already registered.')


class CompanyRegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    company_name = StringField('Company Name', validators=[DataRequired(), Length(max=150)])
    industry = StringField('Industry', validators=[Optional(), Length(max=100)])
    website = StringField('Website', validators=[Optional(), Length(max=200)])
    hr_name = StringField('HR Contact Name', validators=[DataRequired(), Length(max=100)])
    hr_phone = StringField('HR Phone', validators=[Optional(), Length(max=20)])
    description = TextAreaField('Company Description', validators=[Optional()])
    submit = SubmitField('Register')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('This email is already registered.')


class DriveForm(FlaskForm):
    job_title = StringField('Job Title', validators=[DataRequired(), Length(max=150)])
    description = TextAreaField('Job Description', validators=[Optional()])
    location = StringField('Location', validators=[Optional(), Length(max=100)])
    salary_package = StringField('Salary Package (LPA)', validators=[Optional(), Length(max=50)])
    eligibility_criteria = TextAreaField('Eligibility Criteria', validators=[Optional()])
    min_cgpa = FloatField('Minimum CGPA Required', validators=[Optional(), NumberRange(min=0.0, max=10.0)], default=0.0)
    deadline = DateField('Application Deadline', validators=[DataRequired()])
    submit = SubmitField('Create Drive')


class StudentProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=20)])
    branch = SelectField('Branch', choices=[
        ('Computer Science', 'Computer Science'),
        ('Information Technology', 'Information Technology'),
        ('Electronics', 'Electronics'),
        ('Electrical', 'Electrical'),
        ('Mechanical', 'Mechanical'),
        ('Civil', 'Civil'),
        ('Chemical', 'Chemical'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    cgpa = FloatField('CGPA', validators=[DataRequired(), NumberRange(min=0.0, max=10.0)])
    resume = FileField('Upload Resume', validators=[
        FileAllowed(['pdf', 'doc', 'docx'], 'Only PDF, DOC and DOCX files are allowed.')
    ])
    submit = SubmitField('Update Profile')


class ApplicationForm(FlaskForm):
    resume = FileField('Attach Resume (PDF/DOC)', validators=[
        DataRequired('Please upload your resume to apply.'),
        FileAllowed(['pdf', 'doc', 'docx'], 'Only PDF, DOC and DOCX files are allowed.')
    ])
    submit = SubmitField('Apply')
