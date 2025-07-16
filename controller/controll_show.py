from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User, Client, Contract
from authenitication_authorisation import authenticate
from sqlalchemy.exc import SAWarning
import warnings

warnings.filterwarnings("ignore", category=SAWarning)

engine = create_engine("sqlite:///data/data.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()


def get_my_clients_or_events(obj_model):
    """
    Returns the clients and events associated with the logged-in user.
    """
    request_usr, msg = get_actual_user()
    if msg is not None:
        return msg
    return session.query(obj_model).filter_by(user_id=request_usr.id).all()


def get_my_contracts():
    """
    Returns the contracts associated with the logged-in user.
    """
    clients = get_my_clients_or_events(Client)
    if not clients:
        return "You have no clients."
    contracts = []
    for client in clients:
        client_contracts = session.query(Contract).filter_by(
            client_id=client.id).all()
        contracts.extend(client_contracts)
    return contracts


def get_actual_user():
    """
    Returns the currently authenticated user.
    """
    usr_dict = authenticate()
    if usr_dict is None:
        return None, "You are not authenticated."
    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()
    return request_usr, None
