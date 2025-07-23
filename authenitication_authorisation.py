from models import User, Client
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from sqlalchemy.exc import SAWarning
import warnings

import jwt
import os
import typer
import functools

warnings.filterwarnings("ignore", category=SAWarning)

load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()


# class AuthError(Exception):
#     """
#     Creating new Exception
#     """
#     def __init__(self, message):
#         super().__init__(message)
#         self.message = message


# def check_authotication_authorisation(role=None):
#     """
#     Check if the user is authenticated and if he has the
#     authorisations to operate.
#     """
#     user, _ = get_actual_user()
#     if user is None:
#         raise AuthError("You are not authenticated")
#     perm, _ = permission(role, user)
#     if perm is False:
#         raise AuthError("You do not have any permission for this operation")
#     return user


def authenticate():
    try:
        token = my_token()
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        return user_diction
    except Exception as e:
        print(f"An error occurred while authenticating: {e}")
        return None


def verify_authentication_permission(type_name: str,
                                     role_list: list[str]) -> str | None:
    request_usr, msg = get_actual_user()
    if msg is not None:
        return msg
    perm, _ = permission(role_list, request_usr)
    if perm is False:
        return f"You have no credentials to {type_name}"


def call_auth_permission(type_name: str, roles: list[str]):
    """
    Decorator to call authentication and permission checks
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            msg = verify_authentication_permission(type_name=type_name,
                                                   role_list=roles)
            if msg is not None:
                print(msg)
                return False

            return func(*args, **kwargs)
        return wrapper

    return decorator


def verify_user(role: str, obj: str):
    def callback(r: str):
        request_user, msg = get_actual_user()
        if msg is not None:
            typer.echo("Sorry you are not authenticated")
            raise typer.Exit(code=1)
        if request_user.role not in role:
            typer.echo(f"No credentioals to create a {obj}")
            raise typer.Exit(code=1)
        return r
    return callback


def permission_create_user(user):
    try:
        return user.role == "admin"
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False


def permission(role_list: list[str], user: User):
    try:
        if user.role in role_list:
            return True, user
        return False, None
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False, None


def verify_client(email):
    return session.query(Client).filter_by(email=email).first()
    # try:
    #     client = session.query(Client).filter_by(email=email).first()
    #     return client
    # except Exception:
    #     return False


def my_token():
    txt = open('token.txt').read()
    return txt[6:len(txt)-1]


def get_actual_user():
    """
    Returns the currently authenticated user.
    """
    usr_dict = authenticate()
    if usr_dict is None:
        return None, "You are not authenticated."
    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()
    return request_usr, None
