from authenification import verify_client
from controller.basic import BasicPilot

from controller.contract import ControllEvent

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Get the SQLAlchemy engine logger
load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=False)
with engine.connect() as conn:
    print("  ")

Session = sessionmaker(bind=engine)
session = Session()


class CrudEvent(BasicPilot):

    def all_events():
        return ControllEvent(session).all()

    def get_event(key, field):
        return ControllEvent(session).get(key, field)

    @classmethod
    def create_event(cls, data, perm_list, contract_nb, user_email):
        pass

    @classmethod
    def update_event(cls, key, field, field_name, val):
        instance = cls(ControllEvent, session)
        confirm, msg = super(cls, instance).update_obj(
            key, field, field_name, val)
        if confirm is None:
            if "not the permission" in msg:
                return False, f"You have {msg} to update the event"
            return False, "You are not authenticated"
        return True, ""        

    @classmethod
    def delete_event(cls, key, key_val):
        instance = cls(ControllEvent, session)
        confirm, msg =  super(cls, instance).delete_obj(key, key_val,
                                                          ['admin', 'trade', 'support'])
        if confirm:
            return True, ""
        if "not the permission" in msg:
            return False, f"You have {msg} to delete the event"
        return False, "You are not authenticated"
