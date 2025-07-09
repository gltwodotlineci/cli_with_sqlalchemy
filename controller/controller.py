from models import User, Client, Contract, Event
from authenification import authenticate, permission_create_user, \
    permission
from controller.client import ControllClient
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


def session_obj(obj):
    session.add(obj)
    session.commit()


def create_user(name: str, email: str, password: str, role: str) -> None:
    usr_dict = authenticate()
    if usr_dict is None:
        msg0 = "You are not authenticated, please login before"
        msg1 = " you want to create a new user"
        msg = msg0 + msg1
        return None, msg

    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()

    if permission_create_user(request_usr) is False:
        msg = "You have no credentials to create a new user"
        return None, msg

    user = User(name=name, email=email,
                password=password, role=role)
    return user, ""


def create_client(full_name: str, email: str,
                  company_name: str) -> None:
    usr_dict = authenticate()
    if usr_dict is None:
        msg0 = "You are not authenticated, please login before"
        msg1 = " you want to create a new client"
        msg = msg0 + msg1
        return None, msg

    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()

    perm, user = permission(["trade", "admin"], request_usr)

    if perm is False:
        msg = "You have no credentials to create a new client"
        return None, msg
    data = {"partner_id": user.id, "full_name": full_name, "email": email,
            "company_name": company_name}
    return ControllClient(session).create(data), ""


def create_contract(client_email: str, number: str, amount: int,
                    rest: int) -> None:
    usr_dict = authenticate()
    if usr_dict is None:
        msg0 = "You are not authenticated, please login before"
        msg1 = " you want to create a contract"
        msg = msg0 + msg1
        return None, msg

    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()
    perm, _ = permission(["manager", "admin"], request_usr)

    if perm is False:
        msg = "You have no credentials to create a contract"
        return None, msg
    client = get_client(client_email)
    if client is None:
        msg = "The email of the client does not exists, please check again"
        return None, msg

    contract = Contract(client_id=client.id, number=number,
                        amount=amount, rest_amount=rest)

    return contract, ""


def create_event(client_email: str, contract_nb: str, starting_date: str,
                 ending_date: str, support_email: str, location: str,
                 atendees: int, note: str):
    usr_dict = authenticate()
    if usr_dict is None:
        msg0 = "You are not authenticated, please login before"
        msg1 = " you want to create an event"
        msg = msg0 + msg1
        return None, msg

    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()
    perm, _ = permission(["trade", "admin", "support"], request_usr)
    client = get_client(client_email)
    contract = get_contract(contract_nb)
    support = valid_user_support(support_email)

    if client is None:
        msg = "The email of the client does not exists, please check again"
        return None, msg
    if contract is None:
        msg = "The contract number does not exists, please check again"
        return None, msg
    if support is None:
        msg = "The email of the support does not exist or its user is not"
        msg += " a support user, please check again"
        return None, msg
    if perm is False:
        msg = "You have no credentials to create an event"
        return None, msg
    event = Event(client_id=client.id, contract_id=contract.id,
                  starting_date=starting_date, ending_date=ending_date,
                  user_id=support.id, location=location,
                  atendees=atendees, note=note)
    return event, ""


def get_client(email: str):
    try:
        client = session.query(Client).filter_by(email=email).first()
        return client
    except Exception as e:
        print(f"An error occurred while retrieving the client: {e}")
        return None


def get_contract(nb_contract: str):
    try:
        contract = session.query(Contract).filter_by(
            number=nb_contract).first()
        return contract
    except Exception as e:
        print(f"An error occurred while retrieving the contract: {e}")
        return None


def login_usr(email: str, password) -> User | None:

    try:
        print(" ")
        user = session.query(User).filter_by(email=email,
                                             password=password).first()
        now = datetime.now(timezone.utc)
        payload = {"id": str(user.id),
                   "iat": now,
                   "exp": now + timedelta(minutes=45)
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


def update_cl(key, field, full_name):
    cl = ControllClient(session).get_client(key, field)
    data = cl.__dict__
    data["full_name"] = full_name
    ControllClient(session).update(key, field, data)
    cl = ControllClient(session).get_client(key, field)
