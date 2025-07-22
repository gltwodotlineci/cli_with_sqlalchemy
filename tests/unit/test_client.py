from tests.test_models_db import UserFactory, ClientFactory
from models import Base, User, Client

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app
import pytest
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from datetime import datetime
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
def patch_user_client():
    """
    patching a client and the user authentication with its permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, test_session):
        mock_usr = None
        if dict_usr:
            # mock user
            mock_usr = UserFactory.build(id=dict_usr.get("id"),
                                         email="admin@mail.fr")
            mock_usr.role = user_role
            # mock client
            existing_client = ClientFactory.build(email="existing_cl@mail.fr")
            test_session.add(existing_client)
            test_session.add(mock_usr)
            test_session.commit()
            
        # with patch('authenitication_authorisation.get_actual_user', return_value=(mock_usr, None)), \
        with patch('main.session', test_session):
            yield

    return _patch


@pytest.mark.parametrize("full_name, email, company_name, exit, dict_usr," \
"user_role",[('Sandra B', 'new_cl@mail.fr', "No Logo", 0, {'id':3}, 'admin'),
             ('Anto No', 'cl2@mail.fr', "No B", 0, None, 'manager')])
def test_create_client(full_name, email, company_name, exit, dict_usr,
                       user_role, test_session, patch_user_client):
    """
    Test the creatio of a client
    """
    dt_input = f"{full_name}\n{email}\n{company_name}\n"
    with patch_user_client(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-client'], input=dt_input)
        created_cl = test_session.query(Client).filter_by(email=email).first()

    assert res.exit_code == exit
    if created_cl:
        assert created_cl.full_name == full_name
    else:
        assert created_cl is None
    
    print("RES EXIT CODE:::: ", res.output)
