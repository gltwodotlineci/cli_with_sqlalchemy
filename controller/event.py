from models import Event
from sqlalchemy.orm.attributes import flag_modified
from datetime import datetime


class CrudEvent:
    """
    Add, update, delete user
    """
    def __init__(self, session):
        self.session = session

    def create(self, data: dict) -> Event:
        event = Event(**data)
        self.session.add(event)
        self.session.commit()
        return event

    def get(self, key, field):
        event = self.session.query(Event).filter_by(
            **{key: field}).first()
        return event

    def all(self):
        return self.session.query(Event).all()

    def update(self, key, key_val, field_name, data):
        event = self.get(key, key_val)
        setattr(event, field_name, data)
        self.session.add(event)
        self.session.commit()

    def delete(self, key, field):
        event = self.get(key, field)
        if event:
            self.session.delete(event)
            self.session.flush()
            self.session.commit()
            return True, "The event has been deleted"

        return False, f"There is no event with {key} = {field}"
