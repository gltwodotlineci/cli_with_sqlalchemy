from controller.basic import BasicPilot
from validator import valid_user_support

from controller.event import ControllEvent
from controller.contract import ControllContract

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
    def create_event(cls, data, perm_list, contract_nb, support_email):
        contract = ControllContract(session).get("number", contract_nb)
        support = valid_user_support(support_email)
        if contract is None or support is None:
            msg = "Wrong contract number or email support"
            return None, msg
        data["contract_id"] = contract.id
        data["user_id"] = support.id
        data['client_id'] = contract.client.id

        instance = cls(ControllEvent, session)
        _, msg = super(cls, instance).create_obj(perm_list)
        return ControllEvent(session).create(data), ""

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
        confirm, msg = super(cls, instance).delete_obj(key, key_val,
                                                       ['admin',
                                                        'trade',
                                                        'support'])
        if confirm:
            return True, ""
        if "not the permission" in msg:
            return False, f"You have {msg} to delete the event"
        return False, "You are not authenticated"
