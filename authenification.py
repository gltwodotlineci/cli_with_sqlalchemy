from models import User, Base, Client, Contract, Event
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.exc import NoResultFound
from dotenv import load_dotenv
import jwt, os

load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=True)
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
        return False# change to return None


def permission_create_user():# add just user as parameter
    try:
        token = my_token()
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        user = session.query(User).filter_by(id=user_diction.get("id")).first()
        return user.role == "admin"
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False


def permission(role:str):
    try:
        token = my_token()
        secret = os.getenv('SECRET')
        user_diction = jwt.decode(token, key=secret, algorithms=['HS256', ])
        user = session.query(User).filter_by(id=user_diction.get("id")).first()
        if user.role == role or user.role == "admin":
            return True, user
        return False, None
    except Exception as e:
        print(f"An error occurred while checking permissions: {e}")
        return False, None


def my_token():
    txt = open('token.txt').read()
    return txt[6:len(txt)-1]