from tests.test_models_db import UserFactory, ContractFactory, ClientFactory
from models import Base, Contract

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_contract_nb, update_contract_rest, \
update_contract_signed, erease_contract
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
    Patching contract, user and contract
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
                msg0 = "You have no credentials"
            mock_cl = ClientFactory.build(email=client_email)
            mock_contract = ContractFactory.build(number="12AB", id=19)
            old_c = ContractFactory.build(number="12EX")
            test_session.add_all([mock_usr, mock_contract, old_c, mock_cl])
        with patch('authenitication_authorisation.'
                   'verify_authentication_permission', return_value=msg0), \
             patch('main.session', test_session):
            yield
    return _patch


@pytest.mark.parametrize('client_email, number, amount, rest_amount,'
                         'dict_usr, user_role,',
                         [('new_cl@mail.fr', '21ZA', 5000, 4500, {"id": 9},
                           'manager'),
                          ('some_cl@mail.fr', '22ZB', 6000, 5000, None, None),
                          ('no_perm@mail.fr', '32BZ', 6000, 5000, {"id": 8},
                           'support'),
                          ('dublicate@mail.fr', '12AB', 6000, 5000, {"id": 6},
                           'admin'),
                          ('no_client@mail.fr', '74G5', 6500, 4500, {"id": 5},
                           'admin')])
def test_create_contract(client_email, number, amount, rest_amount, dict_usr,
                         user_role, test_session, patch_contract):

    dt_input = f"{client_email}\n{number}\n{amount}\n{rest_amount}\n"
    with patch_contract(dict_usr, user_role, client_email, test_session):
        runner.invoke(app, ['create-contract'], input=dt_input)
        contract = test_session.query(Contract).filter_by(
            number=number).first()

    if client_email == "new_cl@mail.fr":
        assert contract.client.email == client_email
        assert contract.number == number
    elif client_email == "dublicate@mail.fr":
        assert contract.client.email != client_email
    else:
        assert contract is None


@pytest.mark.parametrize("client_email, key, key_val, new_nb, dict_usr,"
                         "user_role",
                         [("doom@mail.fr", "id", 19, "12SE", {"id": 33},
                           'manager'),
                          ("doom@mail.fr", "id", 19, "21SE", None, None),
                          ("doom@mail.fr", "id", 19, "1PER", {"id": 23},
                           'support')])
                        #    ('dublicate@mail.fr', "id", 19, '12EX',
                        #     {"id":6}, 'admin'),
def test_update_contract_nb(client_email, key, key_val, new_nb, dict_usr,
                            user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    with patch_contract(dict_usr, user_role, client_email, test_session):
        update_contract_nb(key=key, key_val=key_val, val=new_nb)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    if new_nb == '12SE':
        assert contract.number == new_nb
    elif new_nb == "1PER" or new_nb == "12EX":
        assert contract.number != new_nb
    else:
        assert contract is None


@pytest.mark.parametrize("client_email, key, key_val, rest_amount, dict_usr,"
                         "user_role",
                         [("doom@mail.fr", "id", 19, 123123, {"id": 33},
                           'admin'),
                          ("doom2@mail.fr", "id", 19, 566, None, None),
                          ("doom3@mail.fr", "id", 19, 400, {"id": 23},
                           'support')])
def test_update_contract_rest(client_email, key, key_val, rest_amount,
                              dict_usr, user_role, test_session,
                              patch_contract):
    """
    Test the updating contract number
    """
    with patch_contract(dict_usr, user_role, client_email, test_session):
        update_contract_rest(key=key, key_val=key_val, val=rest_amount)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    if client_email == "doom@mail.fr":
        assert contract.rest_amount == rest_amount
    elif client_email == "doom3@mail.fr":
        assert contract.rest_amount != rest_amount
    else:
        assert contract is None


@pytest.mark.parametrize("client_email, key, key_val, sigend, dict_usr,"
                         "user_role",
                         [("doom1@mail.fr", "id", 19, "True",
                           {"id": 33}, 'manager'),
                          ("doom2@mail.fr", "id", 19, "True",
                           None, None),
                          ("doom3@mail.fr", "id", 19, "True",
                           {"id": 23}, 'support')])
def test_update_contract_signed(client_email, key, key_val, sigend, dict_usr,
                                user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    with patch_contract(dict_usr, user_role, client_email, test_session):
        update_contract_signed(key=key, key_val=key_val, val=sigend)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    if client_email == "doom1@mail.fr":
        assert contract.sigend is True
    elif client_email == "doom3@mail.fr":
        assert contract.sigend is not True
    else:
        assert contract is None


@pytest.mark.parametrize("key, key_val, dict_usr, user_role, client_email, conf_del",
                         [("number", "12AB", {"id": 3}, "admin", "cl@mail.fr",
                           True),
                          ("number", "12AB", None, None, "cl@mail.fr", False),
                          ("number", "12AB", {"id": 4}, "support", "cl@mail.fr",
                           False)])
def test_delete_contract(key, key_val, dict_usr, user_role, client_email,
                         conf_del, test_session, patch_contract):
    """
    Test delete given client
    """
    with patch_contract(dict_usr, user_role, client_email, test_session):
        res = erease_contract(key=key, key_val=key_val)
        contract = test_session.query(Contract).filter_by(email=key_val).first()


        assert res is conf_del
        if user_role == 'support':
            assert contract.email == key_val
        else:
            contract is None
