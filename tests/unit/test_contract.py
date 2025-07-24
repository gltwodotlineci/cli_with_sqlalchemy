from tests.test_models_db import UserFactory, ContractFactory, ClientFactory
from models import Base, User, Contract

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import pytest

runner = CliRunner()


@pytest.fixture(scope='function')
def test_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def patch_contract():
    """
    Patching client, user and contract
    and user authentication with permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, client_email, test_session):
        if client_email == "no_client@mail.fr":
            client_email = "other@mail.fr"
        mock_usr = None
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            mock_usr = UserFactory.build(id=dict_usr.get("id"),
                                        email="admin@mail.fr")
            mock_usr.role = user_role
            if user_role not in ['admin', 'manager']:
                msg0 = "You have no credentials create a new client"       
            mock_cl = ClientFactory.build(email=client_email)
            mock_contract = ContractFactory.build(number="12AB")

            test_session.add(mock_contract)
            test_session.add(mock_usr)
            test_session.add(mock_cl)
            test_session.commit()
        with patch('authenitication_authorisation.verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch


@pytest.mark.parametrize('client_email, number, amount, rest_amount, dict_usr,' \
'user_role,',[('new_cl@mail.fr', '21ZA', 5000, 4500, {"id":9}, 'manager'),
              ('some_cl@mail.fr', '22ZB', 6000, 5000, None, None),
              ('no_perm@mail.fr', '32BZ', 6000, 5000, {"id":8}, 'support'),
              ('dublicate@mail.fr', '12AB', 6000, 5000, {"id":6}, 'admin'),
              ('no_client@mail.fr', '74G5', 6500, 4500, {"id":5}, 'admin')
              ])
def test_create_contract(client_email, number, amount, rest_amount, dict_usr,
                         user_role, test_session, patch_contract):

    dt_input = f"{client_email}\n{number}\n{amount}\n{rest_amount}\n"
    with patch_contract(dict_usr, user_role, client_email, test_session):
        res = runner.invoke(app, ['create-contract'], input=dt_input)
        contract = test_session.query(Contract).filter_by(
            number=number).first()

    if client_email == "new_cl@mail.fr":    
        assert contract.client.email == client_email
        assert contract.number == number
    elif client_email == "dublicate@mail.fr":
        assert contract.client.email != client_email
    else:
        assert contract is None
