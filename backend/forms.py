from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length

# ---------------------------
# Vendor Registration Form
# ---------------------------
class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=8, max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    business_name = StringField('Business Name', validators=[DataRequired(), Length(min=2, max=120)])
    submit = SubmitField('Register')


# ---------------------------
# Login Form
# ---------------------------
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


# ---------------------------
# Vendor Wallet Form
# ---------------------------
class WalletForm(FlaskForm):
    provider = SelectField('Provider', choices=[('MTN MoMo', 'MTN MoMo'), ('Orange Money', 'Orange Money')], validators=[DataRequired()])
    wallet_number = StringField('Wallet Number', validators=[DataRequired(), Length(min=5, max=50)])
    label = StringField('Label (optional)')
    submit = SubmitField('Add Wallet')
