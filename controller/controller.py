from models import User, Client, Contract, Event
from controller.client import CrudClient
from controller.user import CrudUser
from controller.contract import CrudContract
from controller.event import CrudEvent
# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta
import jwt
import os
from dotenv import load_dotenv

# Get the SQLAlchemy engine logger

load_dotenv(dotenv_path='.env', override=True)
# engine = create_engine("sqlite:///data/data.db", echo=False)
# with engine.connect() as conn:
#     print("  ")

# Session = sessionmaker(bind=engine)
# session0 = Session()

class_names = {1: User, 2: Client, 3: Contract, 4: Event}
crud_dict_nb = {1: CrudUser, 2: CrudClient,
                3: CrudContract, 4: CrudEvent}


def login_usr(email: str, password, session) -> User | None:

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


def disconnect() -> str:
    try:
        with open("token.txt", "w") as f:
            f.write("TOKEN=A1.B1.C1")
        return True, "You have been logged out successfully."
    except Exception as e:
        return False, f"An error occurred while logging out: {e}"


def create_user(data: dict, session) -> User:
    """
    Verifying if the new user is unique than creating and sending it
    """
    email = data.get('email')
    existing_usr = session.query(User).filter_by(email=email).first()
    if existing_usr:
        return None, "The user with the given email allredy exists"
    try:
        user = CrudUser(session=session).create(data)
        return user, f"The new user {user.name} has been created"
    except Exception as e:
        return None, f"Error {e} occured while creating the user"


def create_client(data: dict, session) -> Client | None:
    """
    Verifying uniqunes of client, creating and sending it
    """
    email = data.get('email')
    existing_client = session.query(Client).filter_by(email=email).first()
    if existing_client:
        return None, "The client with the given email allredy exists"
    try:
        client = CrudClient(session=session).create(data)
        return client, "The new client has been created"
    except Exception as e:
        return None, f"Error {e} occured while creating the client"


def create_contract(data: dict, client_email, session) -> Contract:
    """
    Verify client existenc, no double contract number
    create and send contract.
    """
    contract_nb = data.get('number')

    existing_client = session.query(Client).filter_by(
        email=client_email).first()
    if existing_client is None:
        return None, "The client mail does not exist"
    data['client_id'] = existing_client.id
    contract = session.query(Contract).filter_by(number=contract_nb).first()
    if contract:
        return None, "The contract number alredy exist"
    try:
        contract = CrudContract(session=session).create(data)
        return contract, "The new contract has been created"
    except Exception as e:
        return None, f"Error {e} occured while creating the client"


def create_event(data, contract_nb, support_email, session):
    """
    Verify client existenc, no double contract number
    create and send event.
    """
    contract = session.query(Contract).filter_by(number=contract_nb).first()
    user_supp = session.query(User).filter_by(email=support_email).first()
    if not contract:
        return None, "The contract number does not exist"
    if not user_supp:
        return None, "The user email does not exist"
    if user_supp.role not in ['admin', 'support', 'trade']:
        msg = "The user support does not have the credentials to be a support"
        return None, msg
    data["contract_id"] = contract.id
    data["user_id"] = user_supp.id
    data['client_id'] = contract.client.id
    event = CrudEvent(session=session).create(data)
    return event, "The new event has been created"


def update_obj(key, key_val, val, field_name, selected_cls_nb, session):
    crud_obj = crud_dict_nb[selected_cls_nb]
    obj = crud_obj(session).update(key, key_val=key_val,
                                   field_name=field_name, data=val)
    return obj


def update_email(key, key_val, new_email, session):
    obj_check = session.query(Client).filter_by(email=new_email).first()
    if obj_check is not None:
        return False
    CrudClient(session).update(key, key_val=key_val,
                               field_name="email", data=new_email)
    return True


def update_contract(key, key_val, field_name, new_val, session):
    if field_name == "number":
        obj_check_nb = session.query(Contract).filter_by(
            number=new_val).first()
        if obj_check_nb is None:
            CrudContract(session).update(key, key_val, field_name, new_val)
            return True
        return False
    obj_check_email = session.query(Client).filter_by(email=new_val).first()
    if obj_check_email is None:
        return False
    client_id = obj_check_email.id
    contr = session.query(Contract).filter(getattr(Contract,
                                                   key) == key_val).first()
    contr.client_id = client_id
    session.commit()
    return True


def delete_obj(key, key_val, selected_cls_nb, session):
    selcted_crud = crud_dict_nb[selected_cls_nb]
    del_conf, msg = selcted_crud(session).delete(key, key_val)
    return del_conf, msg


def show_element(key, key_val, selected_cls_nb, session):
    selcted_crud = crud_dict_nb[selected_cls_nb]
    return selcted_crud(session).get(key, key_val)


def show_all_objects(selected_cls_nb, session):
    selcted_crud = crud_dict_nb[selected_cls_nb]
    return selcted_crud(session).all()


def all_contracts(session, signed=None, payed=None):
    contracts = CrudContract(session).all()
    if signed is None and payed is None:
        return contracts
    if signed is True:
        contracts_signed = [cont for cont in contracts if cont.sigend is True]
        return contracts_signed
    if signed is False:
        contracts_waiting = [cnt for cnt in contracts if cnt.sigend is False]
        return contracts_waiting
    if payed is True:
        payed = [cnt for cnt in contracts if cnt.rest_amount == 0]
        return payed
    if payed is False:
        non_pay = [cnt for cnt in contracts if cnt.rest_amount > 0]
        return non_pay
