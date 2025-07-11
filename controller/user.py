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

    def get(self, key, field):
        user = self.session.query(User).filter_by(
            **{key: field}).first()
        return user

    def update(self, key, field, data):
        user = self.get(key, field)
        user.name = data["name"]
        flag_modified(user, "name")
        user.company_name = data["role"]
        flag_modified(user, "role")

        self.session.flush()
        self.session.commit()

    def all(self):
        return self.session.query(User).all()

    def delete(self, key, field):
        client = self.get(key, field)
        if client:
            self.session.delete(client)
            self.session.commit()
            return True, "The user has been deleted"

        return False, f"There is no user with {key} = {field}"
