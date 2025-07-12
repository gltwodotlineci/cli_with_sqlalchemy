from models import User
from authenification import authenticate, permission_create_user, \
    permission
from controller.basic import BasicPilot
from controller.client import ControllClient
from controller.user import ControllUser
from controller.contract import ControllContract
from controller.event import ControllEvent
from validator import valid_user_support
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta
import jwt
import os
from dotenv import load_dotenv

# Get the SQLAlchemy engine logger
load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=False)
with engine.connect() as conn:
    print("  ")

Session = sessionmaker(bind=engine)
session = Session()


class CrudUser(BasicPilot):

    @classmethod
    def create_user(cls, data, perm_list):
        instance = cls(ControllUser, session)
        user, msg = super(cls, instance).create_obj(perm_list)
        if user is None:
            return None, msg
        return ControllUser(session).create(data), ""
    
    @classmethod
    def update_user(cls, key, field, field_name, val):
        instance = cls(ControllUser, session)
        confirm, msg = super(cls, instance).update_obj(
            key, field, field_name, val)
        if confirm is None:
            if "not the permission" in msg:
                return False, f"You have {msg} to update the user"
            return False, "You are not authenticated"
        return True, ""

    @classmethod
    def delete_user(cls, key, key_val):
        isinstance = cls(ControllUser, session)
        confirm, msg =  super(cls, isinstance).delete_obj(key, key_val,
                                                          ['admin', 'trade'])
        if confirm:
            return True, ""
        if "not the permission" in msg:
            return False, f"You have {msg} to delete the user"
        return False, "You are not authenticated"

    def all_users():
        return ControllUser(session).all()

    def get_user(key, field):
        return ControllUser(session).get(key, field)
