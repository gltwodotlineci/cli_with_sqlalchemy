from tests.unit.test_show_all import mock_users, mock_clients, mock_events, \
                                     mock_contracts
from models import Base
from main import app

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
import pytest

from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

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


@pytest.mark.parametrize("given_email, dict_usr, user_role, msg, result",
                         [('a@mail.fr', {id: 1}, 'trader',
                           'Email: a@mail.fr , Role: trader', 0),
                          ('b@mail.fr', {id: 1}, 'admin',
                           'Email: b@mail.fr , Role: manager', 0),
                          ('a@mail.fr', None, None,
                           'You are not authenticated.', 1),
                          ('no@mail.fr', {id: 1}, 'admin',
                           'No user found with the email no@mail.fr', 1),
                          ('b@mail.fr', {id: 1}, 'support',
                           'You have no credentials', 1)])
def test_show_user(given_email, dict_usr, user_role, msg,
                   result, test_session, patch_main):
    """
    Testing one user show
    """
    list_acces = ['admin', 'trader']
    mock_users(test_session)
    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = runner.invoke(app, ['user'], input=f"{given_email}\n")

    assert msg in res.output
    assert result == res.exit_code


@pytest.mark.parametrize("given_email, dict_usr, user_role, msg, result",
                         [('c1@mail.fr', {id: 1}, 'trader',
                           'Client email: c1@mail.fr', 0),
                          ('c2@mail.fr', {id: 1}, 'admin',
                           'Client email: c2@mail.fr', 0),
                          ('c2@mail.fr', None, None,
                           'You are not authenticated.', 1),
                          ('no_client@mail.fr', {id: 1}, 'admin',
                           'No client found with email', 1),
                          ('c2@mail.fr', {id: 1}, 'support',
                           'You have no credentials', 1)])
def test_show_client(given_email, dict_usr, user_role, msg,
                     result, test_session, patch_main):
    """
    Show one specific client details
    """
    list_acces = ['admin', 'trader']
    mock_clients(test_session)
    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = runner.invoke(app, ['client'], input=f"{given_email}\n")

    assert msg in res.output
    assert result == res.exit_code


@pytest.mark.parametrize("given_number, dict_usr, user_role, msg, result",
                         [('1111', {id: 1}, 'manager', 'Contract nb: 1111',
                           0),
                          ('1222', {id: 1}, 'admin', 'Contract nb: 1222',
                           0),
                          ('1111', None, None, 'You are not authenticated.',
                           1),
                          ('1NOO', {id: 1}, 'admin',
                           'No contract found with number 1NOO', 1),
                          ('1111', {id: 1}, 'trader',
                           'You have no credentials', 1)])
def test_show_contract(given_number, dict_usr, user_role, msg,
                       result, test_session, patch_main):
    """
    Show one selected contract data test
    """
    list_acces = ['admin', 'manager']
    mock_contracts(test_session)
    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = runner.invoke(app, ['contract'], input=f"{given_number}\n")

    assert msg in res.output
    assert result == res.exit_code


@pytest.mark.parametrize("given_id, dict_usr, user_role,msg, result",
                         [(33, {id: 1}, 'manager', 'ID: 33, Client Name:',
                           0),
                          (36, {id: 1}, 'admin', 'No event found with ID 36.',
                           1),
                          (34, None, None, 'You are not authenticated.',
                           1),
                          (34, {id: 1}, 'support', 'You have no credentials',
                           1)])
def test_show_event(given_id, dict_usr, user_role, msg,
                    result, test_session, patch_main):
    """
    Show one specific event data test
    """
    list_acces = ['admin', 'manager']
    mock_events(test_session)
    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = runner.invoke(app, ['event'], input=f"{given_id}\n")

    assert msg in res.output
    assert result == res.exit_code
