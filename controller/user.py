from models import User
from sqlalchemy.orm.attributes import flag_modified


class ControllUser:
    """
    Add, update, delete user
    """
    def __init__(self, session):
        self.session = session

    def create(self, data: dict) -> User:
        user = User(**data)
        self.session.add(user)
        self.session.commit()
        return user

