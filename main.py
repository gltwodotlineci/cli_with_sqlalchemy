from authenitication_authorisation import verify_user, get_actual_user, permission_create_user, check_authotication_authorisation, AuthError
from sentry_sdk.integrations.typer import TyperIntegration
from typing_extensions import Annotated

from controller.controller_user import PilotUser
from controller.controll_client import PilotClient
from controller.controll_contract import PilotContract
from controller.controll_event import PilotEvent

import controller.controller as controller
import views.show_list as view_all
import validator
import views.show_element as show
import views.show_my_objects as my_obj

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
    prompt=True, callback=validator.check_email_log)],
          mdp: Annotated[str, typer.Option(
              prompt=True, hide_input=True,
              callback=validator.check_password)]):
    user = controller.login_usr(email=email, password=mdp)
    # x = 1 + 'c'
    if user is None:
        print("Incorrect Password or email. Please try again!")
    else:
        print(f"Welcome {user.name}")


@app.command()
def logout():
    _, exit_msg = controller.disconnect()
    print(exit_msg)


"""
User
"""


@app.command()
def create_user(name: Annotated[str, typer.Option(prompt=True)],
                email: Annotated[str, typer.Option(
                    prompt=True, callback=validator.check_valid_email)],
                password: Annotated[str, typer.Option(
                    prompt=True, confirmation_prompt=True, hide_input=True)],
                role: Annotated[str, typer.Option(
                    prompt=True, callback=validator.validate_role)]):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return

    data = {"name": name, "email": email, "password": password, "role": role}  
    usr, msg = controller.create_user(data)
    if usr is None:
        typer.echo(msg)
        return
    typer.echo(msg)
    return


@app.command()
def update_user_name(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="name", val=val,
                                    selected_cls_nb=1)
    if not updated:
        typer.echo("Error, The User name has not been been updated")
    typer.echo("The user name has been updated")


@app.command()
def update_user_role(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="role", val=val,
                                    selected_cls_nb=1)
    if not updated:
        typer.echo("Error, The User role has not been been updated")
    typer.echo("The user role has been updated")


@app.command()
def erease_user(key, key_val):
    del_usr_conf, msg = controller.delete_obj(key, key_val, 1)
    typer.echo(msg)
    return del_usr_conf


"""
Client
"""


@app.command()
def create_client(full_name: Annotated[str, typer.Option(prompt=True,)],
                  email: Annotated[str, typer.Option(
                      prompt=True, callback=validator.check_valid_email)],
                  company_name: Annotated[str, typer.Option(prompt=True)]):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    
    data = {"full_name": full_name, "email": email,
            "company_name": company_name}

    client, msg = controller.create_client(data)
    if client is None:
        print(msg)
    else:
        print(f"The new client {client.full_name} has been created")


@app.command()
def update_client_name(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="name", val=val,
                                    selected_cls_nb=2)

    if not updated:
        typer.echo("Error, The client name has not been been updated")
    typer.echo("The client name has been updated")


@app.command()
def update_client_email(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="email", val=val,
                                    selected_cls_nb=2)

    if not updated:
        typer.echo("Error, The client email has not been been updated")
    typer.echo("The client email has been updated")


@app.command()
def update_client_company(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "trade"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="company_name", val=val,
                                    selected_cls_nb=2)

    if not updated:
        typer.echo("Error, The company name has not been been updated")
    typer.echo("The client's company name has been updated")


@app.command()
def erease_client(key, key_val):
    del_client_conf, msg = controller.delete_obj(key, key_val, 2)
    typer.echo(msg)
    return del_client_conf


"""
Contract
"""


@app.command()
def create_contract(client_email: Annotated[str, typer.Option(
    prompt=True, callback=validator.check_valid_email)],
                    number: Annotated[str, typer.Option(prompt=True)],
                    amount: Annotated[int, typer.Option(
                        prompt=True, callback=validator.amount_check)],
                    rest: Annotated[int, typer.Option(
                        prompt=True, callback=validator.amount_check)]):
    try:
        check_authotication_authorisation(role=["admin", "manager"])
    except AuthError as e:
        typer.echo(f"{e}")
        return

    data = {"number": number, "amount": amount, "rest_amount": rest}

    contract, message = controller.create_contract(data, client_email)
    if contract is None:
        print(message)
    else:
        msg1 = f"The new contract {contract.number} "
        msg2 = f"for mr {contract.client.full_name} has been created"
        print(f" {msg1} + {msg2}")


@app.command()
def update_contract_nb(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "manager"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="number", val=val,
                                    selected_cls_nb=3)

    if not updated:
        typer.echo("Error, The contract number has not been been updated")
    typer.echo("The contract number has been updated")


@app.command()
def update_contract_rest(key, key_val, val):
    try:
        check_authotication_authorisation(role=["admin", "manager"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="rest_amount", val=val,
                                    selected_cls_nb=3)

    if not updated:
        typer.echo("Error, The rest amount has not been been updated")
    typer.echo("The rest amount has been updated")


@app.command()
def update_contract_signed(key, key_val, val):
    if val == "True":
        val = True
    elif val == "False":
        val = False
    try:
        check_authotication_authorisation(role=["admin", "manager"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="sigend", val=val,
                                    selected_cls_nb=3)

    if not updated:
        typer.echo("Error, The signed contract has not been been updated")
    typer.echo("The signed contract has been updated")


@app.command()
def erease_contract(key, key_val):
    del_client_conf, msg = controller.delete_obj(key, key_val, 3)
    typer.echo(msg)
    return del_client_conf


"""
Event
"""


@app.command()
def create_event(contract_nb: Annotated[str, typer.Option(prompt=True)],
                 starting_date: Annotated[str, typer.Option(
                     prompt=True, callback=validator.parse_date)],
                 ending_date: Annotated[str, typer.Option(
                     prompt=True, callback=validator.parse_date)],
                 support_email: Annotated[str, typer.Option(
                     prompt=True, callback=validator.check_email_log)],
                 location: Annotated[str, typer.Option(prompt=True)],
                 atendees: Annotated[int, typer.Option(
                     prompt=True, callback=validator.amount_check)],
                 note: Annotated[str, typer.Option(prompt=True)]):

    try:
        check_authotication_authorisation(role=["trade", "admin", "support"])
    except AuthError as e:
        typer.echo(f"{e}")
        return

    data = {"starting_date": starting_date, "ending_date": ending_date,
            "location": location, "atendees": atendees, "note": note}

    event, message = controller.create_event(data, contract_nb,
                                                support_email)

    if event is None:
        print(message)
    else:
        msg1 = f"The event of {event.starting_date} to {event.starting_date} "
        msg2 = f"for mr {event.client.full_name} has been created"
        print(f" {msg1} {msg2}")


@app.command()
def update_event_start(key, key_val, val):
    try:
        check_authotication_authorisation(role=["trade", "admin", "support"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="starting_date", val=val,
                                    selected_cls_nb=4)

    if not updated:
        typer.echo("Error, The event starting date has not been been updated")
    typer.echo("The event starting date has been updated")


@app.command()
def update_event_end(key, key_val, val):
    try:
        check_authotication_authorisation(role=["trade", "admin", "support"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="ending_date", val=val,
                                    selected_cls_nb=4)

    if not updated:
        typer.echo("Error, The event ending date has not been been updated")
    typer.echo("The event ending date has been updated")


@app.command()
def update_event_location(key, key_val, val):
    try:
        check_authotication_authorisation(role=["trade", "admin", "support"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="location", val=val,
                                    selected_cls_nb=4)

    if not updated:
        typer.echo("Error, The event location has not been been updated")
    typer.echo("The event location has been updated")


@app.command()
def update_event_atendees(key, key_val, val):
    try:
        check_authotication_authorisation(role=["trade", "admin", "support"])
    except AuthError as e:
        typer.echo(f"{e}")
        return
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="atendees", val=val,
                                    selected_cls_nb=4)

    if not updated:
        msg = "Error, The event atendees number has not been been updated"
        typer.echo(msg)
    typer.echo("The event atendees number has been updated")


@app.command()
def erease_event(key, key_val):
    del_ev_conf, msg = controller.delete_obj(key, key_val, 4)
    typer.echo(msg)
    return del_ev_conf

"""
Show
"""


@app.command()
def users():
    view_all.show_users()


@app.command()
def clients():
    view_all.show_clients()


@app.command()
def contracts():
    view_all.show_contracts()


@app.command()
def filtered_contracts():
    m1 = "Please choose one of the next numbers, so yu can select whic kind "
    m2 = "of contract you want to see (signed, unsigned, payed or unpayed)"
    print(f"{m1}{m2}")
    print("for the signed contract wite:          '1' ")
    print("for the unsigned contract write:       '2' ")
    print("for the payed contract write:          '3' ")
    print("for the unpayed contract write:        '4' ")
    x = input("Please Write 1, 2, 3 or 4 ")
    if x in ['1', '2', '3', '4']:
        match x:
            case '1':
                view_all.show_contracts(signed=True)
            case '2':
                view_all.show_contracts(signed=False)
            case '3':
                view_all.show_contracts(payed=True)
            case '4':
                view_all.show_contracts(payed=False)
    print("Plese try again and choose between the numbers 1, 2, 3 or 4")


@app.command()
def events():
    view_all.show_events()


@app.command()
def user(user_id: Annotated[int, typer.Option(prompt=True)]):
    if not show.show_user(user_id):
        print(f"No user found with ID {user_id}.")


@app.command()
def client(client_email:
           Annotated[str, typer.Option(
               prompt=True, callback=validator.check_valid_email)]):

    if not show.show_client(client_email):
        print(f"No client found with email {client_email}.")


@app.command()
def contract(contract_nb: Annotated[str, typer.Option(prompt=True)]):
    if not show.show_contract(contract_nb):
        print(f"No contract found with number {contract_nb}.")


@app.command()
def event(event_id: Annotated[int, typer.Option(prompt=True)]):
    if not show.show_event(event_id):
        print(f"No event found with ID {event_id}.")


@app.command()
def my_clients():
    if not my_obj.show_my_clients():
        print("You have no clients.")


@app.command()
def my_contracts():
    if not my_obj.show_my_contracts():
        print("You have no contracts.")


@app.command()
def my_events():
    if not my_obj.show_my_events():
        print("You have no events.")


if __name__ == "__main__":
    app()
