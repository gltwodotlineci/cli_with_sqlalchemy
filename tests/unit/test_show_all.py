from tests.test_models_db import EventFactory
from models import Base
from tests.unit.test_user import mock_user
from tests.unit.test_client import mock_client
from tests.unit.test_contract import mock_contract

from unittest.mock import patch
from contextlib import contextmanager
from main import users, clients, contracts, events
import pytest
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine


@pytest.fixture(scope='function')
def test_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def mock_users(test_session):
    user1 = mock_user(11, 'a@mail.fr', 'trader')
    user2 = mock_user(12, 'b@mail.fr', 'manager')
    test_session.add_all([user1, user2])
    test_session.commit()


def mock_clients(test_session):
    cl1 = mock_client(id=21, email="c1@mail.fr")
    cl2 = mock_client(id=22, email="c2@mail.fr")
    test_session.add_all([cl1, cl2])
    test_session.commit()


def mock_contracts(test_session):
    contr1 = mock_contract(id=30, number="1111")
    contr2 = mock_contract(id=31, number="1222")
    test_session.add_all([contr1, contr2])
    test_session.commit()


def mock_events(test_session):
    event1 = EventFactory.build(id=33)
    event2 = EventFactory.build(id=34)
    test_session.add_all([event1, event2])
    test_session.commit()


@pytest.fixture
def patch_main():
    """
    Patching event, user and contract
    and user authentication with permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, list_acces, test_session):
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in list_acces:
                msg0 = "You have no credentials"

        with patch('authenitication_authorisation.'
                   'verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch


@pytest.mark.parametrize("dict_usr, user_role, with_data, result",
                         [({id: 1}, 'trader', True, True),
                          ({id: 1}, 'admin', False, False),
                          (None, None, True, False),
                          ({id: 1}, 'manager', True, False)])
def test_show_users(dict_usr, user_role, with_data, result,
                    test_session, patch_main):
    """"
    Testing the show of all users:
    """
    list_acces = ['admin', 'trader']
    if with_data:
        mock_users(test_session=test_session)

    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = users()

    assert res is result


@pytest.mark.parametrize("dict_usr, user_role, with_data, result",
                         [({id: 1}, 'trader', True, True),
                          ({id: 1}, 'admin', False, False),
                          (None, None, True, False),
                          ({id: 1}, 'manager', True, False)])
def test_show_clients(dict_usr, user_role, with_data, result,
                      test_session, patch_main):
    """"
    Testing the show of all clients:
    """
    list_acces = ['admin', 'trader']
    if with_data:
        mock_clients(test_session=test_session)

    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = clients()

    assert res is result


@pytest.mark.parametrize("dict_usr, user_role, with_data, result",
                         [({id: 1}, 'manager', True, True),
                          ({id: 1}, 'admin', False, False),
                          (None, None, True, False),
                          ({id: 1}, 'support', True, False)])
def test_show_contracts(dict_usr, user_role, with_data, result,
                        test_session, patch_main):
    """"
    Testing the show of all contracts:
    """
    list_acces = ['admin', 'trader', 'manager']
    if with_data:
        mock_contracts(test_session=test_session)

    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = contracts()

    assert res is result


@pytest.mark.parametrize("dict_usr, user_role, with_data, result",
                         [({id: 1}, 'support', True, True),
                          ({id: 1}, 'admin', False, False),
                          (None, None, True, False),
                          ({id: 1}, 'manager', True, False)])
def test_show_events(dict_usr, user_role, with_data, result,
                     test_session, patch_main):
    """"
    Testing the show of all contracts:
    """
    list_acces = ['admin', 'trader', 'support']
    if with_data:
        mock_events(test_session=test_session)

    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = events()

    assert res is result
