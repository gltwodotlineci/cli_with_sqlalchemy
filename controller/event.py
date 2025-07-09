from models import Event
from sqlalchemy.orm.attributes import flag_modified


class ControllEvent:
    """
    Add, update, delete user
    """
    def __init__(self, session):
        self.session = session
