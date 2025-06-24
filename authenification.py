from models import User, Base, Client, Contract, Event
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.exc import NoResultFound
from dotenv import load_dotenv
import jwt, os

ENV_PATH = '.env'
load_dotenv(dotenv_path=ENV_PATH, override=True)

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()

def authenticate():
    try:
        token = os.getenv('TOKEN')
        secret = os.getenv('SECRET')
        print(jwt.decode(token, key=secret, algorithms=['HS256', ]))
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        return user_diction
    except Exception as e:
        print(f"An error occurred while authenticating: {e}")
        return False


def permission_create_user():
    try:
        token = os.getenv('TOKEN')
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        user = session.query(User).filter_by(id=user_diction.get("id")).first()
        return True if user.role == "admin" else False
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False


def permission(role:str):
    try:
        token = os.getenv('TOKEN')
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        user = session.query(User).filter_by(id=user_diction.get("id")).first()
        if user.role == role or user.role == "admin":
            return True, user
        return False, None
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False, None
