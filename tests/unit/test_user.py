from tests.test_models_db import UserFactory
from models import Base, User

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_user_name, update_user_role, erase_user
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


def mock_user(id, email="ad@oc.fr", role="admin"):
    user = UserFactory.build(id=id, email=email, role=role)
    return user


@pytest.fixture
def patch_user():
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in ['admin', 'trader']:
                msg0 = "You have no credentials create a new client"
        with patch('main.session', test_session), \
            patch('authenitication_authorisation.'
                  'verify_authentication_permission', return_value=msg0):
            yield
    return _patch


@pytest.mark.parametrize("name, email, msg, exit, dict_usr, user_role,"
                         " password, role",
                         [('Aqif', 'gl9@mail.fr', '', 0,
                           {'id': 33}, 'admin', '123', 'trader'),
                          ('Anna', 'an@mail.fr', 'You are not authenticated.',
                           0, None, None, '123', 'support'),
                          ('Marko', 'mar@mail.fr', 'You have no credentials',
                           0, {'id': 33}, 'manager', '123', 'trader')])
def test_create_user(name, email, msg, exit, dict_usr, user_role,
                     password, role, test_session, patch_user):
    """
    Test the creation of a user
    """
    user = mock_user(id=33, role='admin')
    test_session.add(user)
    test_session.commit()

    dt_input = f"{name}\n{email}\n{password}\n{password}\n{role}"

    with patch_user(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-user'], input=dt_input)
        created_usr = test_session.query(User).filter_by(email=email).first()

    assert res.exit_code == exit
    assert msg in res.output
    if name == "Aqif":
        assert created_usr.name == name
        assert created_usr.email == email
    else:
        assert created_usr is None


@pytest.mark.parametrize("name, email, msg, exit, dict_usr, user_role,"
                         " password, role",
                         [('Décard Jédà', 'ad@oc.fr', 'Invalid email:', 1,
                           {'id': 3}, 'trader', '123', 'manager')])
def test_no_dublicate_user(name, email, msg, exit, dict_usr, user_role,
                           password, role, test_session, patch_user):
    """
    Test the non creation of user with repeted email
    """
    user = mock_user(id=33)
    test_session.add(user)
    test_session.commit()

    dt_input = f"{name}\n{email}\n{password}\n{password}\n{role}"

    with patch_user(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-user'], input=dt_input)
        created_usr = test_session.query(User).filter_by(email=email).first()

    assert res.exit_code == exit
    assert msg in res.output
    assert created_usr.name != name
    assert created_usr.role != role


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("id", 1, "Nuovo", {"id": 1}, 'trader'),
                          ("id", 2, "Nonov", None, None),
                          ("id", 3, "Nonov", {"id": 2}, 'manager')])
def test_update_user_name(key, key_val, new_name, dict_usr,
                          user_role, test_session, patch_user):
    """
    Testing the name updating of the user
    """
    user0 = mock_user(id=33)
    user = UserFactory.build(id=key_val, role='manager')
    test_session.add_all([user0, user])
    test_session.commit()
    """
    Test the updating of a user
    """
    with patch_user(dict_usr, user_role, test_session):
        update_user_name(key=key, key_val=key_val, val=new_name)
        user = test_session.query(User).filter_by(id=key_val).first()

    if new_name == "Nuovo":
        assert user.name == new_name
    else:
        assert user.name != new_name


@pytest.mark.parametrize("key, key_val, new_role, dict_usr, user_role,",
                         [("id", 1, "trader", {"id": 1}, 'admin'),
                          ("id", 1, "support", None, None),
                          ("id", 1, "admin", {"id": 2}, 'support')])
def test_update_user_role(key, key_val, new_role, dict_usr, user_role,
                          test_session, patch_user):
    """
    Test the updating the role of the user
    """
    user0 = mock_user(id=33)
    user = UserFactory.build(id=key_val, role='manager')
    test_session.add_all([user0, user])
    test_session.commit()
    with patch_user(dict_usr, user_role, test_session):
        update_user_role(key=key, key_val=key_val, val=new_role)
        user = test_session.query(User).filter_by(id=key_val).first()

    if new_role == "trader":
        assert user.role == new_role
    else:
        assert user.role != new_role


@pytest.mark.parametrize("key, key_val, dict_usr, user_role, conf_delete",
                         [("id", 33, {"id": 1}, "admin", True),
                          ("id", 33, None, None, False),
                          ("id", 33, {"id": 1}, "support", False)])
def test_delete_user(key, key_val, dict_usr, user_role, conf_delete,
                     test_session, patch_user):
    """
    Test delete given user
    """
    usr = UserFactory.build(id=33, role='manager')
    test_session.add(usr)
    test_session.commit()
    with patch_user(dict_usr, user_role, test_session):
        erase_user(key=key, key_val=key_val)
        user = test_session.query(User).filter_by(id=33).first()

        if conf_delete:
            assert user is None
        else:
            assert user is not None
