from models import Contract
from sqlalchemy.orm.attributes import flag_modified


class CrudContract:
    """
    Add, update, delete user
    """
    def __init__(self, session):
        self.session = session

    def create(self, data: dict) -> Contract:
        contract = Contract(**data)
        self.session.add(contract)
        self.session.commit()
        return contract

    def get(self, key, key_val):
        contract = self.session.query(Contract).filter_by(
            **{key: key_val}).first()
        return contract

    def update(self, key, key_val, field_name, data):
        contract = self.get(key, key_val)
        print("_______________")
        print("VAL: ", data)
        print("_______________")
        setattr(contract, field_name, data)
        self.add(contract)
        self.session.commit()

    def all(self):
        return self.session.query(Contract).all()

    def delete(self, key, key_val):
        contract = self.get(key, key_val)
        if contract:
            self.session.delete(contract)
            self.session.flush()
            self.session.commit()
            return True, "The contract has been deleted"

        return False, f"There is no contract with {key} = {key_val}"
