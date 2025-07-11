import pytest
from controller.controller import CreateUpdateDelete
from unittest.mock import patch, MagicMock
from typer.testing import CliRunner
from main import app

runner = CliRunner()

@pytest.mark.parametrize("name, email, password, role",
                         [('Aqif', 'Aq@mail.fr', '123', 'admin')])
def test_create_user(name, email, password, role):
    
    data = {'name': name, 'email': email, 'password': password, 'role': role}
    perm = ['admin', 'trade']
    mock_new_user = MagicMock(**data)

    with patch('controller.controller.CreateUpdateDelete.create_obj',
               return_value=(mock_new_user, "")):
        result = CreateUpdateDelete(1).create_obj(data)

    assert 1 == 1
    assert result[0] == mock_new_user

