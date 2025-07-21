from tests.test_models_db import UserFactory
from models import Base, User

from unittest.mock import patch, MagicMock
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_user_name
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import pytest
import tests.test_models_db as test_db
import controller.controller as controller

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
def patch_user():
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        mock_usr = None
        if dict_usr:
            mock_usr = UserFactory.build(id=dict_usr.get("id"))
            mock_usr.role = user_role
            test_session.add(mock_usr)
            test_session.commit()

        with patch('authenitication_authorisation.authenticate', return_value=dict_usr), \
             patch('main.session', test_session), \
             patch('authenitication_authorisation.session.query') as query:

            query.return_value.get.return_value = mock_usr
            yield  mock_usr

    return _patch


@pytest.mark.parametrize("name, email, msg, exit, dict_usr, user_role," \
" password, role",
                         [('Aqif', 'gl9@mail.fr', '', 0,
                           {'id': 1}, 'admin', '123', 'trade'),
                          ('Anna', 'an@mail.fr', 'You are not authenticated.', 0, None,
                           None, '123', 'support'),
                          ('Marko', 'mar@mail.fr', 'You have no credentials', 0, {'id': 1},
                           'manager', '123', 'trade'),
                          ('Njazi', 'gl9@mail.fr', 'You have no credentials', 0,
                           {'id': 1}, 'admin', '123', 'trade')
                        ])
def test_create_user(name, email, msg, exit, dict_usr, user_role,
             password, role, test_session, patch_user):
    """
    Test the creation of a user
    """
    dt_input = f"{name}\n{email}\n{password}\n{password}\n{role}"

    with patch_user(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-user'], input=dt_input)
        created_usr = test_session.query(User).filter_by(email=email).first()
    assert res.exit_code == exit
    assert msg in res.output

    if created_usr:
        assert created_usr.name == name
    else:
        assert created_usr is None


@pytest.mark.parametrize("key, key_val, new_name, dict_usr, user_role",
                         [("id", 2, "Nuovo", {"id":1}, 'admin'),
                          ("id", 2, "Nuovo2", False, 'manager')])
def test_update_user_name(key, key_val, new_name, dict_usr,
                          user_role, test_session, patch_user):
    """
    Test the updating of a user
    """
    with patch_user(dict_usr, user_role, test_session):
        old_user = UserFactory.build(id=key_val, name="OldName")
        test_session.add(old_user)
        test_session.commit()
        res = update_user_name(key=key, key_val=key_val, session=test_session)

        updated_usr = test_session.query(User).get(key_val)

    if dict_usr is False:
        assert res is False
        return
    if user_role is None:
        assert res is False
    else:
        assert updated_usr.name == new_name
