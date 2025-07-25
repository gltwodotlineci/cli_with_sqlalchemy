from tests.test_models_db import UserFactory, ContractFactory,\
ClientFactory, EventFactory
from models import Base, Event

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_contract_nb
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


@pytest.fixture
def patch_event():
    """
    Patching event, user and contract
    and user authentication with permission
    """
    @contextmanager
    def _patch(dict_usr, user_role, contract_nb, test_session, support_email):
        mock_usr = None
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            mock_usr = UserFactory.build(id=dict_usr.get("id"),
                                        email="admin@mail.fr")
            mock_usr.role = user_role
            mock_contract = ContractFactory.build(number=contract_nb)
            test_session.add_all([mock_usr, mock_contract])
            test_session.commit()
        with patch('authenitication_authorisation.verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch            
