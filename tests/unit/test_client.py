from unittest.mock import patch, MagicMock
from contextlib import contextmanager
from typer.testing import CliRunner
from main import app
import pytest

runner = CliRunner()


@pytest.mark.parametrize("full_name, email, company_name, msg, exit, auth, perm",
                         [('Anne Sana', 'an@mail.fr', 'New Comp A',
                           'The new client', 0, True, True),
                          ('Luna J', 'ln@mail.fr', 'New Comp B',
                           'No permission', 0, True, False),
                          ('Marko Tropoja', 'mar@mail.fr', 'New Comp C',
                           'no authentication', 0, False, False),
                          ('Existing', 'exist@mail.fr', 'Existing',
                           'Client allredy exist', 0, False, False)])
def test_client(full_name, email, company_name, msg, exit, auth, perm):
    dt_input = f"{full_name}\n{email}\n{company_name}"
    mock_client = MagicMock()
    mock_client.full_name = full_name
    mock_client.email = email
    mock_client.company_name = company_name

    return_val = (mock_client, "Client allredy exist")

    if auth is False:
        return_val = (None, "no authentication")
    if auth is True and perm is False:
        return_val = (None, "No permission")
    if email == "exist@mail.fr":
        return_val = (None, "Client allredy exist")

    with patch('main.CrudClient.create_client', return_value=return_val):
        res = runner.invoke(app, ['create-client'], input=dt_input)

    assert res.exit_code == exit
    assert msg in res.output
