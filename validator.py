from models import User
from controller.controll_show import verify_authentication_permission

from email_validator import validate_email, EmailNotValidError
from datetime import datetime, date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SAWarning

import warnings
import typer

warnings.filterwarnings("ignore", category=SAWarning)

engine = create_engine("sqlite:///data/data.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()


def check_valid_email(value: str) -> str:
    try:
        validate_email(value)
        if check_existing_user(value):
            raise typer.BadParameter(f"Email '{value}' already exists.")
        return value
    except EmailNotValidError as e:
        raise typer.BadParameter(f"Invalid email: {e}")


def check_email_log(value: str) -> str:
    excep_val = [";", ":", "!", "?", "#", "$", "%", "^", "&", "*", "(", ")"]
    if any(char in value for char in excep_val):
        raise typer.BadParameter("Email must not contain special characters")
    return value


def check_password(value: str) -> str:
    if len(value) < 3:
        msg = "Password must be at least 3 characters long."
        raise typer.BadParameter(msg)
    return value


def amount_check(value: int) -> int:
    if value.is_integer() is False:
        raise typer.BadParameter("Amount must be an integer.")
    if value <= 0:
        raise typer.BadParameter("Amount must be greater than zero.")
    return value


def check_existing_user(value: str) -> str:
    existing_user = session.query(User).filter_by(email=value).first()
    if existing_user:
        return True
    return False


def validate_role(value: str) -> str:
    if value not in ['admin', 'trade', 'manager', 'support']:
        msg0 = "Invalid role. "
        msg1 = "Please choose from 'admin', 'trade', 'manager', 'support'."
        msg = f"{msg0}{msg1}"
        raise typer.BadParameter(msg)
    return value


def parse_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise typer.BadParameter("Date must be in YYYY-MM-DD format")


def valid_user_support(value: str) -> User:
    check_email_log(value)
    try:
        user = session.query(User).filter_by(email=value).first()
        if user is None:
            print("No user found with the provided email.")
            return None
        if user.role == "support":
            return user
        print("The user is not a support user.")
        return None
    except Exception as e:
        print(f"An error occurred while retrieving the user: {e}")
        return None
