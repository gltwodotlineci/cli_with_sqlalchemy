# Welcome to a CRM app developped in command line interface.
## This application will be used to create clients, contracts and event. The creation and view of this data will be executed by the user based on its authentication and authorisation

First, we start by creating the virtual environment.
``` bash
sudo apt update
sudo apt install python3-venv
# Starting the virtual environment
python3 -m venv env
source ./env/bin/activate
```

Now that we have the virtual environment we can start by adding the application in local.
### Download repository
``` bash
git clone https://github.com/gltwodotlineci/cli_with_sqlalchemy.git
# Or if we have the SSH key in the github account:
git clone git@github.com:gltwodotlineci/cli_with_sqlalchemy.git
```
```bash
# Now we can add the dependences:
# First, let's enter to the root of the app.
cd cli_with_sqlalchemy
python -m pip install -r requirements.txt
# Or
python3 -m pip install -r requirements.txt
```
### Verify Pep8 criterias
```bash
flake8 models.py main.py
flake8 tests
flake8 controller/
flake8 views/
```
