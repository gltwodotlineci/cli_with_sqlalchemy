from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User, Client, Contract, Event
from authenification import authenticate, permission

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()


def verify_authentication_permission(type_name: str,
                                     role_list: list[str]) -> str | None:
    usr_dict = authenticate()
    if usr_dict is None:
        return "You are not authenticated."
    request_usr = session.query(User).filter_by(id=usr_dict.get("id")).first()
    perm, _ = permission(role_list, request_usr)
    if perm is False:
        return f"You have no credentials to view {type_name}."


def send_objects(obj_model):
    return session.query(obj_model).all()
