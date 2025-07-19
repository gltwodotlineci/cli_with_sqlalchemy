from tests.test_models_db import UserFactory
from models import Base, User

from unittest.mock import patch, MagicMock
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app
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


@pytest.mark.parametrize("name, email, msg, exit, dict_usr, user_role," \
" password, role",
                         [('Aqif', 'gl9@mail.fr', '', 0,
                           {'id': 1}, 'admin', '123', 'trade'),
                          ('Anna', 'an@mail.fr', 'You are not authenticated.', 0, None,
                           None, '123', 'support'),
                          ('Marko', 'mar@mail.fr', 'You have no credentials', 0, {'id': 1},
                           'manager', '123', 'trade')
                        ])
def test_usr(name, email, msg, exit, dict_usr, user_role,
             password, role, test_session):
    dt_input = f"{name}\n{email}\n{password}\n{password}\n{role}"

    mock_usr = None
    if dict_usr:
        mock_usr = UserFactory.build(id=dict_usr.get('id'))
        mock_usr.role = user_role

    with patch('authenitication_authorisation.authenticate',
               return_value=dict_usr), \
         patch('main.session', test_session), \
         patch('authenitication_authorisation.session.query') as query:

        query.return_value.get.return_value = mock_usr

        res = runner.invoke(app, ['create-user'], input=dt_input)

        created_usr = test_session.query(User).filter_by(email=email).first()


    assert 0 == exit
    assert msg in res.output
    if created_usr:
        assert created_usr.name == name
    else:
        created_usr is None


def test_create_user_in_temp_db(test_session):
    UserFactory._meta.sqlalchemy_session = test_session
    user = UserFactory.create(email="test@mail.fr")

    db_user = test_session.query(User).filter_by(id=user.id).first()
    assert db_user is not None
    assert db_user.name == user.name
