from tests.test_models_db import UserFactory, ClientFactory
from models import Base, Client

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_client_name, update_client_email, erease_client
from tests.unit.test_user import mock_user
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
def patch_client():
    """
    patching a client and the user authentication with its permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        mock_usr = None
        msg0 = "You are not authenticated."
        if dict_usr:
            # mock user
            msg0 = None
            # mock_usr = UserFactory.build(id=dict_usr.get("id"),
            #                              email="admin@mail.fr")
            # mock_usr.role = user_role
            # if user_role not in ['admin', 'trade']:
            #     msg0 = "You have no credentials create a new client"
            # mock client
            existing_client = ClientFactory.build(email="existing_cl@mail.fr",
                                                  id=99)
            test_session.add(existing_client)
            # test_session.add(mock_usr)
            test_session.commit()

        with patch('authenitication_authorisation.'
                   'verify_authentication_permission', return_value=msg0), \
             patch('main.session', test_session):

            yield

    return _patch


@pytest.mark.parametrize("full_name, email, company_name, exit, dict_usr,"
                         "user_role, msg",
                         [('Sandra B', 'new_cl@mail.fr', "No Logo", 0,
                           {'id': 99}, 'trade', "The new client Sandra B"),
                          ('Anto No', 'cl2@mail.fr', "No B", 0, {"id": 4},
                           'manager', 'You have no credentials'),
                          ('Anto No', 'cl3@mail.fr', "J&S", 0, None, None,
                           'You are not authenticated.'),
                          ('Dublicate', 'existing_cl@mail.fr', "Exist", 0,
                           {"id": 99}, 'admin',
                           'The client with the given email allredy exists')])
def test_create_client(full_name, email, company_name, exit, dict_usr,
                       user_role, msg, test_session, patch_client):
    """
    Test the creation new client
    """
    user = mock_user(id=99)
    test_session.add(user)
    test_session.commit()
    if full_name == "Dublicate":
        email = "existing_cl@mail.fr"
    dt_input = f"{full_name}\n{email}\n{company_name}\n"
    with patch_client(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-client'], input=dt_input)
        created_cl = test_session.query(Client).filter_by(email=email).first()

    assert res.exit_code == exit
    assert msg in res.output

    if created_cl and full_name != "Dublicate":
        assert created_cl.full_name == full_name
    elif full_name == "Dublicate":
        assert created_cl.full_name != full_name
        assert created_cl.id == 99
    else:
        assert created_cl is None


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("id", 99, "Neo M", {"id": 23}, 'trade'),
                          ("id", 99, "Noa Arth", None, 'trade'),
                          ("id", 99, "Noa Parid", {"id": 24}, 'manager')
                          ])
def test_update_client_name(key, key_val, new_name, dict_usr, user_role,
                            test_session, patch_client):
    """
    Test the updating name value of the client
    """
    with patch_client(dict_usr, user_role, test_session):
        update_client_name(key=key, key_val=key_val, val=new_name)
        client = test_session.query(Client).filter_by(id=key_val).first()
    if new_name == 'Neo M':
        assert client.full_name == new_name
    if dict_usr is None:
        assert client is None


@pytest.mark.parametrize("key, key_val, new_email, dict_usr, user_role",
                         [("id", 99, "Neo@mail.fr", {"id": 3}, 'trade'),
                          ("id", 99, "no_a@mail.fr", None, 'trade'),
                          ("id", 99, "no_p@mail.fr", {"id": 4}, 'manager')
                          ])
def test_update_client_email(key, key_val, new_email, dict_usr, user_role,
                             test_session, patch_client):
    """
    Test the updating email value of the client
    """
    with patch_client(dict_usr, user_role, test_session):
        update_client_email(key=key, key_val=key_val, val=new_email)
        client = test_session.query(Client).filter_by(id=key_val).first()

    if new_email == 'Neo@mail.fr':
        assert client.email == new_email
    elif new_email == "no_p@mail.fr":
        assert client.email != new_email
    else:
        assert client is None


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("id", 99, "New Comp M", {"id": 3}, 'trade'),
                          ("id", 99, "No Logo", None, 'trade'),
                          ("id", 99, "No Perm", {"id": 4}, 'manager')
                          ])
def test_update_client_company(key, key_val, new_name, dict_usr, user_role,
                               test_session, patch_client):
    """
    Test the updating company name value of the client
    """
    with patch_client(dict_usr, user_role, test_session):
        update_client_name(key=key, key_val=key_val, val=new_name)
        client = test_session.query(Client).filter_by(id=key_val).first()
    if new_name == 'New Comp M':
        assert client.full_name == new_name
    if dict_usr is None:
        assert client is None


@pytest.mark.parametrize("key, key_val, dict_usr, user_role, conf_delete",
                         [("email", "existing_cl@mail.fr", {"id": 3},
                           "admin", True),
                          ("email", "existing_cl@mail.fr", None, None,
                           False),
                          ("email", "existing_cl@mail.fr", {"id": 4},
                           "support", False)])
def test_delete_client(key, key_val, dict_usr, user_role, conf_delete,
                     test_session, patch_client):
    """
    Test delete given client
    """
    with patch_client(dict_usr, user_role, test_session):
        res = erease_client(key=key, key_val=key_val)
        client = test_session.query(Client).filter_by(email=key_val).first()


        assert res is conf_delete
        if user_role == 'support':
            assert client.email == key_val
        else:
            client is None
          
