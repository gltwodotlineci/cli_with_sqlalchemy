from models import User
from sqlalchemy.orm.attributes import flag_modified


class CrudUser:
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

    def get(self, key, key_val):
        user = self.session.query(User).filter_by(
            **{key: key_val}).first()
        return user

    def update(self, key, key_val, data):
        user = self.get(key, key_val)
        for key, val in data.items():
            setattr(user, key, val)
        # user.name = data["name"]
        # flag_modified(user, "name")
        # # user.company_name = data["role"]
        # flag_modified(user, "role")

        # self.session.refresh(user)
        self.session.commit()

    def all(self):
        return self.session.query(User).all()

    def delete(self, key, key_val):
        user = self.get(key, key_val)
        if user:
            self.session.delete(user)
            self.session.commit()
            return True, "The user has been deleted"

        return False, f"There is no user with {key} = {key_val}"
