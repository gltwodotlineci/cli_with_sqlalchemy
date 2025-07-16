from models import Client
from sqlalchemy.orm.attributes import flag_modified


class CrudClient:
    """
    Add, update, delete client
    """
    def __init__(self, session):
        self.session = session

    def get(self, key, field):
        client = self.session.query(Client).filter_by(
            **{key: field}).first()
        return client

    def create(self, data: dict) -> Client:
        client = Client(**data)
        self.session.add(client)
        self.session.commit()
        return client

    def update(self, key, field, data):
        client = self.get(key, field)
        client.full_name = data["full_name"]
        flag_modified(client, "full_name")
        client.email = data['email']
        # flag_modified(client, "email")
        client.company_name = data["company_name"]
        # flag_modified(client, "company_name")

        # self.session.flush()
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
