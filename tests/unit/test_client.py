from tests.test_models_db import ClientFactory
from models import Base, Client

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_client_name, update_cl_email, erease_client, \
                 update_client_company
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


def mock_client(id=98, email="existing_cl@mail.fr"):
    client = ClientFactory.build(id=id, email=email)
    return client


@pytest.fixture
def patch_client():
    """
    patching a client and the user authentication with its permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in ['admin', 'trader']:
                msg0 = "You have no credentials create a new client"

        with patch('authenitication_authorisation.'
                   'verify_authentication_permission', return_value=msg0), \
             patch('main.session', test_session):

            yield

    return _patch


@pytest.mark.parametrize("full_name, email, company_name, exit, dict_usr,"
                         "user_role, msg",
                         [('Sandra B', 'new_cl@mail.fr', "No Logo", 0,
                           {'id': 99}, 'trader', "The new client Sandra B"),
                          ('Anto No', 'cl3@mail.fr', "J&S", 0, None, None,
                           'You are not authenticated.'),
                          ('Anto No', 'cl2@mail.fr', "No B", 0, {"id": 99},
                           'manager', 'You have no credentials')])
def test_create_client(full_name, email, company_name, exit, dict_usr,
                       user_role, msg, test_session, patch_client):
    """
    Test the creation new client
    """
    client = mock_client()
    test_session.add(client)
    test_session.commit()

    dt_input = f"{full_name}\n{email}\n{company_name}\n"
    with patch_client(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-client'], input=dt_input)
        created_cl = test_session.query(Client).filter_by(email=email).first()

    assert res.exit_code == exit
    assert msg in res.output

    if full_name == "Sandra B":
        assert created_cl.full_name == full_name
    else:
        assert created_cl is None


@pytest.mark.parametrize("full_name, email, company_name, exit, dict_usr,"
                         "user_role, msg",
                         [('Dublicate', 'existing_cl@mail.fr', "Exist", 0,
                           {"id": 99}, 'admin',
                           'The client with the given email allredy exists')])
def test_no_dublicate_client_email(full_name, email, company_name,
                                   exit, dict_usr, user_role, msg,
                                   test_session, patch_client):
    """
    Test the non creation of a new client with an axistent email
    """
    client = mock_client()
    test_session.add(client)
    test_session.commit()

    dt_input = f"{full_name}\n{email}\n{company_name}\n"
    with patch_client(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-client'], input=dt_input)
        created_cl = test_session.query(Client).filter_by(email=email).first()

    assert res.exit_code == exit
    assert msg in res.output
    assert created_cl.full_name != full_name


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("email", "existing_cl@mail.fr", "Neo M",
                           {"id": 99}, 'trader'),
                          ("email", "existing_cl@mail.fr", "Noa Arth",
                           None, None),
                          ("email", "existing_cl@mail.fr", "Noa Parid",
                           {"id": 99}, 'manager')])
def test_update_client_name(key, key_val, new_name, dict_usr, user_role,
                            test_session, patch_client):
    """
    Test the updating name value of the client
    """
    client = mock_client()
    test_session.add(client)
    test_session.commit()
    with patch_client(dict_usr, user_role, test_session):
        update_client_name(key=key, key_val=key_val, val=new_name)
        client = test_session.query(Client).filter_by(email=key_val).first()
    if new_name == 'Neo M':
        assert client.full_name == new_name
    else:
        assert client.full_name != new_name


@pytest.mark.parametrize("key, key_val, new_email, dict_usr, user_role",
                         [("id", 98, "Neo@mail.fr", {"id": 99}, 'trader'),
                          ("id", 98, "no_a@mail.fr", None, None),
                          ("id", 98, "no_p@mail.fr", {"id": 4}, 'manager')])
def test_update_client_email(key, key_val, new_email, dict_usr, user_role,
                             test_session, patch_client):
    """
    Test the updating email value of the client
    """
    client = mock_client()
    test_session.add(client)
    test_session.commit()
    with patch_client(dict_usr, user_role, test_session):
        update_cl_email(key=key, key_val=key_val, val=new_email)
        updated_cl = test_session.query(Client).filter_by(id=key_val).first()
    if new_email == 'Neo@mail.fr':
        assert updated_cl.email == new_email
    else:
        assert updated_cl.email != new_email


@pytest.mark.parametrize("key, key_val, new_email, dict_usr, user_role",
                         [("id", 98, "Neo@mail.fr", {"id": 99}, 'trader'),])
def test_update_no_dublicate_email(key, key_val, new_email, dict_usr,
                                   user_role, test_session, patch_client):
    """
    Test the updating email but avoidn dublicate email
    """
    client = mock_client()
    cl2 = mock_client(id=91, email=new_email)
    test_session.add_all([client, cl2])
    test_session.commit()
    with patch_client(dict_usr, user_role, test_session):
        update_cl_email(key=key, key_val=key_val, val=new_email)
        updated_cl = test_session.query(Client).filter_by(id=key_val).first()

        assert updated_cl.email != new_email


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("id", 98, "New Comp M", {"id": 3}, 'trader'),
                          ("id", 98, "No Logo", None, None),
                          ("id", 98, "No Perm", {"id": 4}, 'manager')])
def test_update_client_company(key, key_val, new_name, dict_usr, user_role,
                               test_session, patch_client):
    """
    Test the updating company name value of the client
    """
    client = mock_client()
    test_session.add(client)
    test_session.commit()
    with patch_client(dict_usr, user_role, test_session):
        update_client_company(key=key, key_val=key_val, val=new_name)
        updated_cl = test_session.query(Client).filter_by(id=key_val).first()
    if new_name == 'New Comp M':
        assert updated_cl.company_name == new_name
    else:
        assert updated_cl.company_name != new_name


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
    client = mock_client()
    test_session.add(client)
    test_session.commit()
    with patch_client(dict_usr, user_role, test_session):
        erease_client(key=key, key_val=key_val)
        client = test_session.query(Client).filter_by(email=key_val).first()

        if conf_delete:
            assert client is None
        else:
            assert client is not None
