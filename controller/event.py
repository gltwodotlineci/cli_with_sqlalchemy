from models import Event
from sqlalchemy.orm.attributes import flag_modified


class ControllEvent:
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

    def update(self, key, field, data):
        event = self.get(key, field)
        event.number = data["starting_date"]
        flag_modified(event, "starting_date")
        event.company_name = data["ending_date"]
        flag_modified(event, "ending_date")
        event.company_name = data["location"]
        flag_modified(event, "location")
        event.company_name = data["atendees"]
        flag_modified(event, "atendees")

        self.session.flush()
        self.session.commit()

    def delete(self, key, field):
        event = self.get(key, field)
        if event:
            self.session.delete(event)
            self.session.flush()
            self.session.commit()
            return "The event has been deleted"

        return f"There is no event with {key} = {field}"
