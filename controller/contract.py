from models import Contract
from sqlalchemy.orm.attributes import flag_modified


class ControllContract:
    """
    Add, update, delete user
    """
    def __init__(self, session):
        self.session = session
