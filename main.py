from controller.controller import login_usr, create_user, session_obj, \
     create_client, create_contract, create_event, disconnect
from authenification import verify_user
from views.show_list import show_clients, show_contracts, show_events, \
    show_users
from validator import validate_role, check_valid_email, check_email_log, \
    amount_check, parse_date, check_password
from views.show_element import show_user, show_client, show_contract, \
    show_event
from views.show_my_objects import show_my_clients, show_my_contracts, \
    show_my_events
from sentry_sdk.integrations.typer import TyperIntegration

from typing_extensions import Annotated
import typer
import sentry_sdk
import os
import dotenv

dotenv.load_dotenv('.env')

sentry_sdk.init(
    dsn=os.getenv("SENTRY_KEY"),
    # Add data like request headers and IP for users,
    send_default_pii=True,
    integrations=[TyperIntegration()],
)

app = typer.Typer()


@app.command()
def login(email: Annotated[str, typer.Option(
    prompt=True, callback=check_email_log)],
          mdp: Annotated[str, typer.Option(
              prompt=True, hide_input=True, callback=check_password)]):
    user = login_usr(email=email, password=mdp)
    # x = 1 + 'c'
    if user is None:
        print("Incorrect Password or email. Please try again!")
    else:
        print(f"Welcome {user.name}")


@app.command()
def logout():
    disconnect()




@app.command()
def add_user(user: Annotated[str,
                             typer.Option(prompt="Are authenticated",
                                          callback=verify_user(
                                              ['admin'], 'user'))],
             name: Annotated[str, typer.Option(prompt=True)],
             email: Annotated[str, typer.Option(prompt=True,
                                                callback=check_valid_email)],
             password: Annotated[str,
                                 typer.Option(prompt=True,
                                              confirmation_prompt=True,
                                              hide_input=True)],
             role: Annotated[str, typer.Option(prompt=True,
                                               callback=validate_role)]):
    usr, msg = create_user(name=name, email=email,
                           password=password, role=role)
    if usr is None:
        print(msg)
    else:
        session_obj(usr)


@app.command()
def add_client(user: Annotated[str, typer.Option(
    prompt="Are authenticated",
    callback=verify_user(["trade", "admin"], 'client'))],
               full_name: Annotated[str, typer.Option(prompt=True,)],
               email: Annotated[str, typer.Option(
                   prompt=True, callback=check_valid_email)],
               company_name: Annotated[str, typer.Option(prompt=True)]):
    client, message = create_client(full_name=full_name, email=email,
                                    company_name=company_name)
    if client is None:
        print(message)
    else:
        session_obj(client)


@app.command()
def add_contract(user: Annotated[str, typer.Option(
    prompt="Are authenticated",
    callback=verify_user(["manager", "admin"], 'contract'))],
                 client_email: Annotated[str, typer.Option(
                     prompt=True, callback=check_valid_email)],
                 number: Annotated[str, typer.Option(prompt=True)],
                 amount: Annotated[int, typer.Option(
                     prompt=True, callback=amount_check)],
                 rest: Annotated[int, typer.Option(
                     prompt=True, callback=amount_check)]):
    contract, message = create_contract(client_email=client_email,
                                        number=number, amount=amount,
                                        rest=rest)
    if contract is None:
        print(message)
    else:
        session_obj(contract)


@app.command()
def add_event(user: Annotated[str, typer.Option(
    prompt="Are authenticated",
    callback=verify_user(["trade", "admin", "support"], 'event'))],
              cl_email: Annotated[str, typer.Option(
                  prompt=True, callback=check_valid_email)],
              contract_nb: Annotated[str, typer.Option(prompt=True)],
              starting_date: Annotated[str, typer.Option(prompt=True,
                                                         callback=parse_date)],
              ending_date: Annotated[str, typer.Option(prompt=True,
                                                       callback=parse_date)],
              support_email: Annotated[str, typer.Option(
                  prompt=True, callback=check_email_log)],
              location: Annotated[str, typer.Option(prompt=True)],
              atendees: Annotated[int, typer.Option(prompt=True,
                                                    callback=amount_check)],
              note: Annotated[str, typer.Option(prompt=True)]):
    event, message = create_event(client_email=cl_email,
                                  contract_nb=contract_nb,
                                  starting_date=starting_date,
                                  ending_date=ending_date,
                                  support_email=support_email,
                                  location=location, atendees=atendees,
                                  note=note)
    if event is None:
        print(message)
    else:
        session_obj(event)


@app.command()
def users():
    show_users()


@app.command()
def clients():
    show_clients()


@app.command()
def contracts():
    show_contracts()


@app.command()
def events():
    show_events()


@app.command()
def test(name: Annotated[str, typer.Option(prompt=True)]):
    print(f"Testing with name: {name}")


@app.command()
def user(user_id: Annotated[int, typer.Option(prompt=True)]):
    if not show_user(user_id):
        print(f"No user found with ID {user_id}.")


@app.command()
def client(client_email: Annotated[str,
                                   typer.Option(prompt=True,
                                                callback=check_valid_email)]):
    if not show_client(client_email):
        print(f"No client found with email {client_email}.")


@app.command()
def contract(contract_nb: Annotated[str, typer.Option(prompt=True)]):
    if not show_contract(contract_nb):
        print(f"No contract found with number {contract_nb}.")


@app.command()
def event(event_id: Annotated[int, typer.Option(prompt=True)]):
    if not show_event(event_id):
        print(f"No event found with ID {event_id}.")


@app.command()
def my_clients():
    if not show_my_clients():
        print("You have no clients.")


@app.command()
def my_contracts():
    if not show_my_contracts():
        print("You have no contracts.")


@app.command()
def my_events():
    if not show_my_events():
        print("You have no events.")


if __name__ == "__main__":
    app()
