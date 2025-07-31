from tests.test_models_db import ContractFactory
from models import Base, Contract
from tests.unit.test_client import mock_client
from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_cntr_nb, update_contract_rest, \
                 update_contract_signed, erease_contract, update_cntr_email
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


def mock_contract(id=19, number="12AB"):
    contract = ContractFactory.build(id=id, number=number)
    return contract


@pytest.fixture
def patch_contract():
    """
    Patching contract, user and contract
    and user authentication with permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        # if client_email == "no_client@mail.fr":
        #     client_email = "other@mail.fr"
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in ['admin', 'manager']:
                msg0 = "You have no credentials"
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
                           'support')])
def test_create_contract(client_email, number, amount, rest_amount, dict_usr,
                         user_role, test_session, patch_contract):
    """
    Test creating contract with cases, identified and authorized,
    non identified and identified and not authorized
    """
    mock_cl = mock_client(email=client_email)
    mock_cntr = mock_contract()
    test_session.add_all([mock_cl, mock_cntr])
    test_session.commit()
    dt_input = f"{client_email}\n{number}\n{amount}\n{rest_amount}\n"
    with patch_contract(dict_usr, user_role, test_session):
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


@pytest.mark.parametrize('client_email, number, amount, rest_amount,'
                         'dict_usr, user_role,',
                         [('dublicate@mail.fr', '12AB', 6000, 5000, {"id": 6},
                           'admin'),
                          ('no_client@mail.fr', '74G5', 6500, 4500, {"id": 5},
                           'admin')])
def test_no_create_cases(client_email, number, amount, rest_amount, dict_usr,
                         user_role, test_session, patch_contract):
    """
    Test creating contract with cases, identified and authorized,
    non identified and identified and not authorized
    """
    mock_cl = mock_client(email="dublicate@mail.fr")
    mock_cntr = mock_contract()
    test_session.add_all([mock_cl, mock_cntr])
    test_session.commit()
    dt_input = f"{client_email}\n{number}\n{amount}\n{rest_amount}\n"
    with patch_contract(dict_usr, user_role, test_session):
        runner.invoke(app, ['create-contract'], input=dt_input)
        contract = test_session.query(Contract).filter_by(
            number=number).first()

    if number == "12AB":
        assert contract.client.email != client_email
    else:
        assert contract is None


@pytest.mark.parametrize("key, key_val, new_nb, dict_usr,"
                         "user_role",
                         [("id", 19, "12SE", {"id": 33},
                           'manager'),
                          ("id", 19, "21SE", None, None),
                          ("id", 19, "1PER", {"id": 23},
                           'support')])
def test_update_contract_nb(key, key_val, new_nb, dict_usr,
                            user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    mock_cntr = mock_contract()
    test_session.add(mock_cntr)
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        update_cntr_nb(key=key, key_val=key_val, val=new_nb)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    if new_nb == '12SE':
        assert contract.number == new_nb
    else:
        assert contract.number != new_nb


@pytest.mark.parametrize("client_email, key, key_val, new_val, dict_usr,"
                         "user_role",
                         [('exist_nb@mail.fr', "id", 19, '12AB',
                           {"id": 6}, 'admin')])
def test_contract_nb_dublicate(client_email, key, key_val, new_val, dict_usr,
                               user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    mock_cl = mock_client(email=client_email)
    mock_cntr = mock_contract()
    mock_2cntr = mock_contract(id=18, number="33CC")
    test_session.add_all([mock_cl, mock_cntr, mock_2cntr])
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        update_cntr_nb(key=id, key_val=18, val=new_val)
        contract = test_session.query(Contract).filter_by(id=18).first()

    assert contract.number != new_val


@pytest.mark.parametrize("client_email, key, key_val, new_val, dict_usr,"
                         "user_role",
                         [("existent_email@mail.fr", "id", 19, "ab@mail.fr",
                           {"id": 6}, 'admin')])
def test_contract_existing_email(client_email, key, key_val, new_val, dict_usr,
                                 user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    mock_cl = mock_client(email=client_email)
    mock_2cntr = mock_contract(id=18, number="33CC")
    test_session.add_all([mock_cl, mock_2cntr])
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        update_cntr_email(key=key, key_val=key_val, val=new_val)
        contract = test_session.query(Contract).filter_by(id=18).first()

    assert contract.client.email == mock_2cntr.client.email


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
    mock_cntr = mock_contract()
    test_session.add(mock_cntr)
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        update_contract_rest(key=key, key_val=key_val, val=rest_amount)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    if client_email == "doom@mail.fr":
        assert contract.rest_amount == rest_amount
    else:
        assert contract.rest_amount != rest_amount


@pytest.mark.parametrize("key, key_val, sigend, state, dict_usr,"
                         "user_role",
                         [("id", 19, "True", True, {"id": 33}, 'manager'),
                          ("id", 19, "True", False, None, None),
                          ("id", 19, "True", False, {"id": 23}, 'support')])
def test_update_contract_signed(key, key_val, sigend, state, dict_usr,
                                user_role, test_session, patch_contract):
    """
    Test the updating contract number
    """
    mock_cntr = mock_contract()
    test_session.add(mock_cntr)
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        update_contract_signed(key=key, key_val=key_val, val=sigend)
        contract = test_session.query(Contract).filter_by(id=key_val).first()

    assert contract.sigend is state


@pytest.mark.parametrize("key, key_val, dict_usr, user_role, conf_del",
                         [("number", "12AB", {"id": 3}, "admin", True),
                          ("number", "12AB", None, None, False),
                          ("number", "12AB", {"id": 4}, "support", False)])
def test_delete_contract(key, key_val, dict_usr, user_role,
                         conf_del, test_session, patch_contract):
    """
    Test delete given contract
    """
    mock_cntr = mock_contract()
    test_session.add(mock_cntr)
    test_session.commit()
    with patch_contract(dict_usr, user_role, test_session):
        erease_contract(key=key, key_val=key_val)
        contract = test_session.query(Contract).filter_by(
            number=key_val).first()

        if conf_del:
            assert contract is None
        else:
            assert contract is not None
