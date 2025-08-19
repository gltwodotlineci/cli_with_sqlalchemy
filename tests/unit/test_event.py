from tests.test_models_db import EventFactory
from datetime import datetime
from models import Base, Event
from tests.unit.test_user import mock_user
from tests.unit.test_contract import mock_contract
from main import app, update_event_location, update_event_attendees, \
                 erease_event, update_event_start, update_event_end

from unittest.mock import patch
from contextlib import contextmanager
from typer.testing import CliRunner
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
    def _patch(dict_usr, user_role, test_session):
        msg0 = "You are not authenticated."
        if dict_usr:
            msg0 = None
            if user_role not in ['admin', 'trader', 'support']:
                msg0 = "You have no credentials"

        with patch('authenitication_authorisation.'
                   'verify_authentication_permission',
                   return_value=msg0), \
             patch('main.session', test_session):
            yield

    return _patch


@pytest.mark.parametrize('dict_usr, contract_nb, starting_date, ending_date,'
                         'support_email, location, atendees, notes, user_role,'
                         'msg',
                         [({'id': 49}, '123A', '2026-01-11', '2026-01-11',
                           'support@mail.fr', 'Kehl', 15, 'No note',
                           'trader', 'The event of 2026-01-11'),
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
                      location, atendees, notes, dict_usr,
                      user_role, test_session, patch_event, msg):
    usr_support = mock_user(id=68, email="support@mail.fr", role="support")
    if contract_nb == "000C":
        mock_cntr = mock_contract(number="999Z")
    else:
        mock_cntr = mock_contract(number=contract_nb)

    test_session.add_all([usr_support, mock_cntr])
    test_session.commit()
    inp0 = f"{contract_nb}\n{starting_date}\n{ending_date}\n{support_email}\n"
    inp1 = f"{location}\n{atendees}\n{notes}\n"
    dt_input = inp0 + inp1
    with patch_event(dict_usr, user_role, test_session):
        res = runner.invoke(app, ['create-event'], input=dt_input)
        event = test_session.query(Event).filter_by(
            location=location, notes=notes).first()

    if contract_nb == "123A":
        assert event.contract.number == "123A"
        assert event.starting_date == datetime(2026, 1, 11, 0, 0)
        assert event.ending_date == datetime(2026, 1, 11, 0, 0)
        assert msg in res.output
    else:
        assert event is None

    assert msg in res.output


@pytest.mark.parametrize('key, key_val, dict_usr,'
                         'new_date, user_role',
                         [('id', 66, {'id': 23}, "2100-10-10", 'admin'),
                          ('id', 66, None, "2100-09-09", None),
                          ('id', 66, {'id': 24}, "2101-01-02", 'manager')])
def test_update_start_date(key, key_val, dict_usr, new_date,
                           user_role, test_session, patch_event):
    """
    Test updating location
    """
    mock_event = EventFactory.build(id=66)
    test_session.add(mock_event)
    test_session.commit()
    with patch_event(dict_usr, user_role, test_session):
        update_event_start(key=key, key_val=key_val, val=new_date)
        event = test_session.query(Event).filter_by(id=key_val).first()

        if new_date == "2100-10-10":
            assert new_date in event.starting_date.strftime("%Y-%m-%d")
        else:
            assert event.starting_date.strftime("%Y-%m-%d") != new_date


@pytest.mark.parametrize('key, key_val, dict_usr,'
                         'new_date, user_role',
                         [('id', 66, {'id': 23}, "2100-10-10", 'admin'),
                          ('id', 66, None, "2100-09-09", None),
                          ('id', 66, {'id': 24}, "2101-01-02", 'manager')])
def test_update_end_date(key, key_val, dict_usr, new_date,
                         user_role, test_session, patch_event):
    """
    Test updating location
    """
    mock_event = EventFactory.build(id=66)
    test_session.add(mock_event)
    test_session.commit()
    with patch_event(dict_usr, user_role, test_session):
        update_event_end(key=key, key_val=key_val, val=new_date)
        event = test_session.query(Event).filter_by(id=key_val).first()

        if new_date == "2100-10-10":
            assert new_date in event.ending_date.strftime("%Y-%m-%d")
        else:
            assert event.ending_date.strftime("%Y-%m-%d") != new_date


@pytest.mark.parametrize('contract_nb, key, key_val, dict_usr,'
                         'new_location, user_role',
                         [('123A', 'id', 66, {'id': 23},
                           'Pale U', 'trader'),
                          ('NOAUTH', 'id', 66, None, "BCD",
                           None),
                          ('NOPER', 'id', 66, {'id': 24},
                           "BCD", 'manager')])
def test_update_location(contract_nb, key, key_val,
                         dict_usr, new_location, user_role, test_session,
                         patch_event):
    """
    Test updating location
    """
    mock_event = EventFactory.build(id=66)
    test_session.add(mock_event)
    test_session.commit()
    with patch_event(dict_usr, user_role, test_session):
        update_event_location(key=key, key_val=key_val, val=new_location)
        event = test_session.query(Event).filter_by(id=key_val).first()

        if contract_nb == "123A":
            assert event.location == new_location
        else:
            assert event.location != new_location


@pytest.mark.parametrize('contract_nb, key, key_val, dict_usr,'
                         'new_attendees, user_role',
                         [('123A', 'id', 66, {'id': 23}, 321, 'trader'),
                          ('NOAUTH', 'id', 66, None, 123, None),
                          ('NOPER', 'id', 66, {'id': 24}, 1, 'manager')])
def test_update_attendees(contract_nb, key, key_val, dict_usr, new_attendees,
                          user_role, test_session, patch_event):
    """
    Test updating location
    """
    mock_event = EventFactory.build(id=66)
    test_session.add(mock_event)
    test_session.commit()
    with patch_event(dict_usr, user_role, test_session):
        update_event_attendees(key=key, key_val=key_val, val=new_attendees)
        event = test_session.query(Event).filter_by(id=key_val).first()

        if contract_nb == "123A":
            event.atendees == new_attendees
        else:
            event.atendees != new_attendees


@pytest.mark.parametrize('key, key_val, dict_usr, user_role, conf_del',
                         [('id', 66, {'id': 23}, 'trader', True),
                          ('id', 66, None, None, False),
                          ('id', 66, {'id': 24}, 'manager', False)])
def test_delete_event(key, key_val, dict_usr, user_role, conf_del,
                      test_session, patch_event):
    """
    Test delete given event
    """
    mock_event = EventFactory.build(id=key_val)
    test_session.add(mock_event)
    test_session.commit()
    with patch_event(dict_usr, user_role, test_session):
        erease_event(key=key, key_val=key_val)
        event = test_session.query(Event).filter_by(id=key_val).first()

        if conf_del:
            assert event is None
        else:
            assert event is not None
