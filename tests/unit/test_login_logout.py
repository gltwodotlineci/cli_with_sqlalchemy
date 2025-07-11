import pytest
from typer.testing import CliRunner
from unittest.mock import patch, MagicMock
from main import app

runner = CliRunner()


@pytest.mark.parametrize("email, password, role, name, response",
                         [("anna@mail.fr", "123", "admin", "Anna",
                           "Welcome Anna"),
                          ("wrong@mail.fr", "123", "trade", "W",
                           "Incorrect Password or email. Please try again!")])
def test_login(email, password, role, name, response):
    mock_user = MagicMock()
    mock_user.email = email
    mock_user.password = password
    mock_user.role = role
    mock_user.name = name
    if email == "wrong@mail.fr":
        mock_user = None

    with patch("controller.controller.login_usr", return_value=mock_user):
        result = runner.invoke(app, ["login"], input=f"{email}\n{password}\n")

    assert result.exit_code == 0
    assert response in result.output


@pytest.mark.parametrize("loged_out_val, msg",
                         [(True, "You have been logged out successfully."),
                          (False, "An error occurred while logging out:")])
def test_logout(loged_out_val, msg):
    with patch("controller.controller.disconnect",
               return_value=(loged_out_val, msg)):
        res2 = runner.invoke(app, ['logout'])

    assert res2.exit_code == 0
    assert msg in res2.output
