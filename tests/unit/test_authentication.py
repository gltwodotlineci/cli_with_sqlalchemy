from unittest.mock import MagicMock
from unittest.mock import patch
from authenitication_authorisation import permission, get_actual_user
from models import Base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import pytest


@pytest.fixture(scope='function')
def test_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.mark.parametrize("list_role, role, expected",
                         [(['admin', 'trader'], "trader", True),
                          (['admin', 'manager'], "trader", False)])
def test_permission(list_role, role, expected):
    mock_user = MagicMock()
    mock_user.role = role

    result, user_or_none = permission(list_role, mock_user)
    assert result == expected
    if expected:
        assert user_or_none == mock_user
    else:
        assert user_or_none is None


@pytest.mark.parametrize(
    "auth_return, db_user, expected_error",
    [(None, None, "You are not authenticated."),
     ({"id": 1}, "mocked_user", None)])
def test_get_actual_user(auth_return, db_user, expected_error):
    with patch("authenitication_authorisation.authenticate",
               return_value=auth_return), \
         patch("main.session.query") as mock_query:
        mock_query.return_value.filter_by.return_value.first. \
            return_value = db_user

        user, error = get_actual_user()

    if auth_return is not None:
        assert user is not None
    else:
        assert error == expected_error
