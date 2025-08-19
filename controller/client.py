from models import Client
from datetime import datetime


class CrudClient:
    """
    Add, update, delete client
    """
    def __init__(self, session):
        self.session = session

    def get(self, key, key_val):
        client = self.session.query(Client).filter_by(
            **{key: key_val}).first()
        return client

    def create(self, data: dict) -> Client:
        client = Client(**data)
        self.session.add(client)
        self.session.commit()
        return client

    def update(self, key, key_val, field_name, data):
        client = self.get(key, key_val)
        setattr(client, field_name, data)
        client.last_update = datetime.now()
        self.session.add(client)
        self.session.commit()

    def all(self):
        return self.session.query(Client).all()

    def delete(self, key, key_val):
        client = self.get(key, key_val)
        if client:
            self.session.delete(client)
            self.session.commit()
            return True, "The client has been deleted"

        return False, f"There is no client with {key} = {key_val}"
