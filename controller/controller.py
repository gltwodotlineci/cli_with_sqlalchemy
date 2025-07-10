from models import User, Client, Contract
from authenification import authenticate, permission_create_user, \
    permission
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

names = {1: "user", 2: "client", 3: "contract", 4: "event"}
controll_classes = {1: ControllUser, 2: ControllClient,
                    3: ControllContract, 4: ControllEvent}


def login_usr(email: str, password) -> User | None:

    try:
        print(" ")
        user = session.query(User).filter_by(email=email,
                                             password=password).first()
        now = datetime.now(timezone.utc)
        payload = {"id": str(user.id),
                   "iat": now,
                   "exp": now + timedelta(minutes=105)
                   }
        secret = os.getenv('SECRET')
        token = jwt.encode(payload, key=secret, algorithm='HS256')
        with open("token.txt", "w") as f:
            f.write(f"TOKEN={token}\n")
        return user
    except Exception as e:
        print(f"No user found with the provided email or password: {e}")
        return None


def disconnect() -> None:
    try:
        with open("token.txt", "w") as f:
            f.write("TOKEN=A1.B1.C1")
        print("You have been logged out successfully.")
    except Exception as e:
        print(f"An error occurred while logging out: {e}")
        return False


class CreateUpdateDelete:
    def __init__(self, ind):
        self.obj_name = names.get(ind)
        self.controll_classe = controll_classes.get(ind)

    def create_obj(self, data, perm_list, client_email=None,
                   contract_nb=None, support_email=None):
        usr_dict = authenticate()
        if usr_dict is None:
            msg0 = "You are not authenticated, please login before"
            msg1 = f" you want to create a new {self.obj_name}"
            msg = msg0 + msg1
            return None, msg

        request_usr = session.query(User).filter_by(
            id=usr_dict.get("id")).first()

        perm, user = permission(perm_list, request_usr)
        if perm is False:
            msg = f"You have no credentials to create a new {self.obj_name}"
            return None, msg

        if self.obj_name == "client":
            data['partner_id'] = user.id

        if self.obj_name == "contract":
            client, msg = get_client(client_email)
            if client is None:
                return None, msg

            data['client_id'] = client.id

        if self.obj_name == "event":
            contract = get_contract(contract_nb)
            support = valid_user_support(support_email)
            if contract is None or support is None:
                msg = "Wrong contract number or email support"
                return None, msg
            data["contract_id"] = contract.id
            data["user_id"] = support.id
            data['client_id'] = contract.client.id

        return self.controll_classe(session).create(data), ""

    def update_obj(self, key, field, field_name, name):
        cl = self.controll_classe(session).get(key, field)
        data = cl.__dict__
        data[field_name] = name
        self.controll_classe(session).update(key, field, data)
        cl = self.controll_classe(session).get(key, field)

    def delete_obj(self, key, field):
        usr_dict = authenticate()
        if usr_dict is None:
            msg0 = "You are not authenticated, please login before"
            msg1 = " you want to create a new user"
            msg = msg0 + msg1
            return None, msg

        request_usr = session.query(User).filter_by(
            id=usr_dict.get("id")).first()
        if permission_create_user(request_usr) is False:
            msg = "You have no credentials to delete the object"
            return None, msg

        self.controll_classe(session).delete(key, field)


def get_client(email: str):
    try:
        client = session.query(Client).filter_by(email=email).first()
        return client, ""
    except Exception as e:
        msg = "The email of the client does not exists, please check again"
        print(f"An error occurred while retrieving the client: {e}")
        return None, msg


def get_contract(nb_contract: str):
    try:
        contract = session.query(Contract).filter_by(
            number=nb_contract).first()
        return contract
    except Exception as e:
        print(f"An error occurred while retrieving the contract: {e}")
        return None



def all_contracts(signed=None, payed=None):
    contracts = ControllContract(session).all_contracts()
    if signed is None and payed is None:
        return contracts
    if signed is True:
        contracts_signed = [cont for cont in contracts if cont.sigend is True]
        return contracts_signed
    if signed is False:
        contracts_waiting = [cont for cont in contracts if cont.sigend is False]
        return contracts_waiting
    if payed is True:
        payed = [cnt for cnt in contracts if cnt.rest_amount == 0]
        return payed
    if payed is False:
        non_pay = [cnt for cnt in contracts if cnt.rest_amount > 0]
        return non_pay
