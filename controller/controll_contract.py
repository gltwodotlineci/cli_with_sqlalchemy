from authenification import verify_client
from controller.basic import BasicPilot
from controller.client import ControllClient
from controller.user import ControllUser
from controller.contract import ControllContract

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


class CrudContract(BasicPilot):

    def all_contracts():
        return ControllContract(session).all()

    def get_contract(key, field):
        return ControllContract(session).get(key, field)

    @classmethod
    def create_contract(cls, data, perm_list, client_email):
        instance = cls(ControllContract, session)
        user, msg = super(cls, instance).create_obj(perm_list)
        if user is None:
            return None, msg
        client = verify_client(client_email)
        if client is None:
            return None, "This cliend does not exist"
        data['client_id'] = client.id
        return ControllContract(session).create(data), ""

    @classmethod
    def update_contract(cls, key, field, field_name, val):
        instance = cls(ControllContract, session)
        confirm, msg = super(cls, instance).update_obj(
            key, field, field_name, val)
        if confirm is None:
            if "not the permission" in msg:
                return False, f"You have {msg} to update the user"
            return False, "You are not authenticated"
        return True, ""

    @classmethod
    def delete_contract(cls, key, key_val):
        isinstance = cls(ControllContract, session)
        confirm, msg =  super(cls, isinstance).delete_obj(key, key_val,
                                                          ['admin', 'trade'])
        if confirm:
            return True, ""
        if "not the permission" in msg:
            return False, f"You have {msg} to delete the user"
        return False, "You are not authenticated"
