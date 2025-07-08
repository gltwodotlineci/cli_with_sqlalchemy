from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User, Client, Contract
from authenification import authenticate, permission
from sqlalchemy.exc import SAWarning
import warnings
import typer
import functools

warnings.filterwarnings("ignore", category=SAWarning)

engine = create_engine("sqlite:///data/data.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()


def verify_user(role: str, obj: str):
    def callback(r: str):
        request_user, msg = get_actual_user()
        if msg is not None:
            typer.echo("Sorry you are not authenticated")
            raise typer.Exit(code=1)
        if request_user.role not in role:
            typer.echo(f"No credentioals to create a {obj}")
            raise typer.Exit(code=1)
        return r
    return callback


def get_objects(obj_model):
    return session.query(obj_model).all()


def get_object(obj_model, obj_ref: int | str, ref_field: str = "id"):
    return session.query(obj_model).filter_by(**{ref_field: obj_ref}).first()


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
