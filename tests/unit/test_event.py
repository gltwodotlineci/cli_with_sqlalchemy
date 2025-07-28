from tests.test_models_db import UserFactory, ContractFactory, EventFactory
from datetime import datetime
from models import Base, Event

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app, update_event_location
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
    def _patch(contract_nb, dict_usr, user_role, support_email, test_session):
        mock_usr = None
        msg0 = "You are not authenticated."
        if contract_nb == "000C":
            contract_nb = "123C"
        if dict_usr:
            msg0 = None
            mock_usr = UserFactory.build(id=dict_usr.get("id"),
                                         email="admin@mail.fr")
            mock_usr.role = "manager"# Need changing based on user restrain

            usr_support = UserFactory.build(id=68, email="support@mail.fr",
                                            role="support")
            if user_role not in ['admin', 'trade', 'support']:
                msg0 = "You have no credentials"
            mock_event = EventFactory.build(id=66)
            mock_contract = ContractFactory.build(number=contract_nb)
            test_session.add_all([mock_usr, usr_support,
                                  mock_contract, mock_event])
            test_session.commit()
        with patch('authenitication_authorisation.'
                   'verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch


@pytest.mark.parametrize('dict_usr, contract_nb, starting_date, ending_date,'
                         'support_email, location, atendees, note, user_role,'
                         'msg',
                         [({'id': 49}, '123A', '2026-01-11', '2026-01-11',
                           'support@mail.fr', 'Kehl', 15, 'No note',
                           'trade', 'The event of 2026-01-11'),
                          (None, 'BZ28', '2026-01-11', '2026-01-11',
                           'support@mail.fr', 'Kehl', 15, 'No auth',
                           None, "You are not authenticated."),
                          ({'id': 47}, '0PER', '2026-01-11', '2026-01-11',
                           'support@mail.fr', 'Kehl', 15, 'No perm',
                           None, "You have no credentials"),
                          ({'id': 46}, '000C', '2026-01-11', '2026-01-11',
                           'support@mail.fr', 'Kehl', 15, 'No contract',
                           "support", "The contract number does not exist"),
                          ({'id': 77}, 'ZW92', '2026-01-11', '2026-01-11',
                           'no_suppsupport@mail.fr', 'Kehl', 5, '0 support',
                           "admin", "The user email does not exist")])
def test_create_event(contract_nb, starting_date, ending_date, support_email,
                      location, atendees, note, dict_usr,
                      user_role, test_session, patch_event, msg):
    inp0 = f"{contract_nb}\n{starting_date}\n{ending_date}\n{support_email}\n"
    inp1 = f"{location}\n{atendees}\n{note}\n"
    dt_input = inp0 + inp1
    with patch_event(contract_nb, dict_usr, user_role,
                     support_email, test_session):
        res = runner.invoke(app, ['create-event'], input=dt_input)
        event = test_session.query(Event).filter_by(
            location=location, note=note).first()

    if contract_nb == "123A":
        assert event.contract.number == "123A"
        assert event.starting_date == datetime(2026, 1, 11, 0, 0)
        assert event.ending_date == datetime(2026, 1, 11, 0, 0)
        assert msg in res.output
    else:
        assert event is None

    assert msg in res.output


@pytest.mark.parametrize('contract_nb, support_email, key, key_val, dict_usr,'
                         'new_location, user_role',
                         [('123A', 'support@email.fr', 'id', 66, {'id': 23},
                           'Pale U', 'trade'),
                          ('NOAUTH', 'support@email.fr', 'id', 66, None, "BCD",
                           None),
                          ('NOPER', 'support@email.fr', 'id', 66, {'id': 24},
                           "BCD", 'manager')])
def test_update_location(contract_nb, support_email, key, key_val,
                         dict_usr, new_location, user_role, test_session,
                         patch_event):
    """
    Test updating location
    """
    with patch_event(contract_nb, dict_usr, user_role,
                     support_email, test_session):
        update_event_location(key=key, key_val=key_val, val=new_location)
        event = test_session.query(Event).filter_by(id=key_val).first()
        print("\n"*3)
        print("EVENT ---- ", event)
        if contract_nb == "123A":
            event.location == new_location
        elif contract_nb == "NOPER":
            event.location != new_location
        else:
            event is None
