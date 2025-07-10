from models import Contract
from sqlalchemy.orm.attributes import flag_modified


class ControllContract:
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

    def get(self, key, field):
        contract = self.session.query(Contract).filter_by(
            **{key: field}).first()
        return contract

    def update(self, key, field, data):
        contract = self.get(key, field)
        contract.number = data["number"]
        flag_modified(contract, "number")
        contract.rest_amount = data["rest_amount"]
        flag_modified(contract, "rest_amount")
        contract.sigend = data["sigend"]
        flag_modified(contract, "sigend")

        self.session.flush()
        self.session.commit()


    def all_contracts(self):
        return self.session.query(Contract).all()

    def delete(self, key, field):
        contract = self.get(key, field)
        if contract:
            self.session.delete(contract)
            self.session.flush()
            self.session.commit()
            return "The contract has been deleted"

        return f"There is no contract with {key} = {field}"
