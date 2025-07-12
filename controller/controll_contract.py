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


class CrudClient(BasicPilot):

    @classmethod
    def create_ccontract(cls, data, perm_list):
        instance = cls(ControllContract, session)
        user, msg = super(cls, instance).create_obj(perm_list)
        if user is None:
            return None, msg
        data['partner_id'] = user.id
        if verify_client(data['email']):
            return None, "Client allredy exist"
        return ControllClient(session).create(data), ""
