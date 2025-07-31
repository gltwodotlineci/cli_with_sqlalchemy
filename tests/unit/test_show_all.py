from tests.test_models_db import ClientFactory
from models import Base, Client, User
from tests.unit.test_user import mock_user

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, users, user, clients, client, contracts, contract, \
                 events, event, filtered_contracts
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
    user1 = mock_user(11, 'a@mail.fr', 'trade')
    user2 = mock_user(12, 'b@mail.fr', 'manager')
    test_session.add_all([user1, user2])
    test_session.commit()
     
@pytest.fixture
def patch_main():
    """
    Patching event, user and contract
    and user authentication with permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in ['admin', 'trade', 'support']:
                msg0 = "You have no credentials"

        with patch('authenitication_authorisation.'
                   'verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch

@pytest.mark.parametrize("with_data",[(True),(False)])
def test_show_users(with_data,test_session, patch_main):
    """"
    Testing the show of all users:
    """
    if with_data:
        mock_users(test_session=test_session)

    test_session.commit()
    with patch_main({id: 1}, "admin", test_session):
            res = users(test_session)

    assert res is with_data

