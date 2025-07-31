from tests.test_models_db import ContractFactory
from models import Base

from unittest.mock import patch
from contextlib import contextmanager
from main import filtered_contracts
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


def mock_contracts(test_session):
    c1 = ContractFactory.build(id=41, amount=10, rest_amount=5, sigend=True)
    c2 = ContractFactory.build(id=42, amount=10, rest_amount=0, sigend=True)
    c3 = ContractFactory.build(id=43, amount=10, rest_amount=5, sigend=False)
    test_session.add_all([c1, c2, c3])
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


@pytest.mark.parametrize("dict_usr, user_role, result",
                         [({id: 1}, 'admin', True), (None, None, False),
                          ({id: 2}, 'support', False)])
def test_filtered_contracts(dict_usr, user_role, result, test_session,
                            patch_main):
    """
    Testing the contracts show, filtered on signed or not
    and also payed or not
    """
    list_acces = ['admin', 'trade', 'manager']
    mock_contracts(test_session)

    with patch_main(dict_usr, user_role, list_acces, test_session):
        res = filtered_contracts()

    assert result == res
