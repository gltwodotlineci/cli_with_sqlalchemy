from unittest.mock import patch, MagicMock
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app
import pytest


runner = CliRunner()


@pytest.mark.parametrize("name, email, msg, exit, auth, perm, password, role",
                         [('Aqif', 'gl9@mail.fr', 'The new user Aqif', 0,
                           True, True, '123', 'trade'),
                          ('Anna', 'an@mail.fr', 'No permission', 0, True,
                           False, '123', 'support'),
                          ('Marko', 'mar@mail.fr', 'no authentication', 0,
                           False, False, '123', 'trade')])
def test_usr(name, email, msg, exit, auth, perm, password, role):
    dt_input = f"{name}\n{email}\n{password}\n{password}\n{role}"

    mock_usr = MagicMock()
    mock_usr.name = name
    mock_usr.email = email
    return_val = (mock_usr, "")

    if auth is False:
        return_val = (None, "no authentication")
    if auth is True and perm is False:
        return_val = (None, "No permission")

    with patch('main.CrudUser.create_user',
               return_value=return_val):
        res = runner.invoke(app, ['create-user'], input=dt_input)
    assert res.exit_code == exit
    assert msg in res.output
