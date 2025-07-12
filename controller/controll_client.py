from models import User, Client
from authenification import authenticate, permission_create_user, \
    permission, verify_client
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


class CrudClient(BasicPilot):

    @classmethod
    def create_client(cls, data, perm_list):
        instance = cls(ControllUser, session)
        user, msg = super(cls, instance).create_obj(perm_list)
        if user is None:
            return None, msg
        data['partner_id'] = user.id
        if verify_client(data['email']):
            return None, "Client allredy exist"
        return ControllClient(session).create(data), ""
    
    @classmethod
    def update_client(cls, key, field, field_name, val):
        if field_name == "email":
            if verify_client(val):
                return False

        instance = cls(ControllClient, session)
        confirm, msg = super(cls, instance).update_obj(
            key, field, field_name, val)
        if confirm is None:
            if "not the permission" in msg:
                return False, f"You have {msg} to update the user"
            return False, "You are not authenticated"
        return True, ""

    @classmethod
    def delete_client(cls, key, key_val):
        isinstance = cls(ControllClient, session)
        confirm, msg =  super(cls, isinstance).delete_obj(key, key_val,
                                                          ['admin', 'trade'])
        if confirm:
            return True, ""
        if "not the permission" in msg:
            return False, f"You have {msg} to delete the user"
        return False, "You are not authenticated"

    def all_clients():
        return ControllClient(session).all()

    def get_client(key, field):
        return ControllClient(session).get(key, field)
