from models import User
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
# from sqlalchemy.orm.exc import NoResultFound
from dotenv import load_dotenv
from sqlalchemy.exc import SAWarning
import warnings

import jwt
import os

warnings.filterwarnings("ignore", category=SAWarning)

load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()


def authenticate():
    try:
        token = my_token()
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        return user_diction
    except Exception as e:
        print(f"An error occurred while authenticating: {e}")
        return None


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


def my_token():
    txt = open('token.txt').read()
    return txt[6:len(txt)-1]
