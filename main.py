from authenitication_authorisation import call_auth_permission
from sentry_sdk.integrations.typer import TyperIntegration
from typing_extensions import Annotated
from datetime import datetime

import controller.controller as controller
import views.show_list as view_all
import validator
import views.show_element as show
import views.show_my_objects as my_obj

import typer
import sentry_sdk
import os
import dotenv
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv(dotenv_path='.env', override=True)

dotenv.load_dotenv('.env')

sentry_sdk.init(
    dsn=os.getenv("SENTRY_KEY"),
    # Add data like request headers and IP for users,
    send_default_pii=True,
    integrations=[TyperIntegration()],
)

app = typer.Typer()

engine = create_engine("sqlite:///data/data.db", echo=False)

Session = sessionmaker(bind=engine)
session = Session()


@app.command()
def login(email: Annotated[str, typer.Option(
    prompt=True, callback=validator.check_email_log)],
          mdp: Annotated[str, typer.Option(
              prompt=True, hide_input=True,
              callback=validator.check_password)]):
    user = controller.login_usr(email=email, password=mdp, session=session)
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
@call_auth_permission("create a new user.", ["trade", "admin"])
def create_user(name: Annotated[str, typer.Option(prompt=True)],
                email: Annotated[str, typer.Option(
                    prompt=True, callback=validator.check_valid_email)],
                password: Annotated[str, typer.Option(
                    prompt=True, confirmation_prompt=True, hide_input=True)],
                role: Annotated[str, typer.Option(
                    prompt=True, callback=validator.validate_role)]):
    """
    Using given data to create new user by calling create obj from controller.
    """
    data = {"name": name, "email": email, "password": password, "role": role}

    usr, msg = controller.create_user(data, session)

    if usr is None:
        typer.echo(msg)
        return
    typer.echo(msg)
    return


@app.command()
@call_auth_permission("update the user.", ["trade", "admin"])
def update_user_name(key, key_val, val):
    """
    Update User name, by choosing objects identifier field
    and the new name
    """
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="name", selected_cls_nb=1,
                              session=session)
        typer.echo("The user name has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the user has not been updated")


@app.command()
@call_auth_permission("update the user.", ["trade", "admin"])
def update_user_role(key, key_val, val):
    """
    Update User role, by choosing objects identifier field
    and the new role
    """
    msg = "Please choose the role between trade, admin, manager or support"
    if val not in ['trade', 'admin', 'manager', 'support']:
        typer.echo(msg)
        return

    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="role", selected_cls_nb=1,
                              session=session)
        typer.echo("The user name has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the user has not been updated")


@app.command()
@call_auth_permission("delete an existing user.", ["admin"])
def erase_user(key, key_val):
    """
    delete given User:
    """
    del_usr_conf, msg = controller.delete_obj(key=key, key_val=key_val,
                                              selected_cls_nb=1,
                                              session=session)
    typer.echo(msg)
    return del_usr_conf


"""
Client
"""


@app.command()
@call_auth_permission("create a new client", ["trade", "admin"])
def create_client(full_name: Annotated[str, typer.Option(prompt=True,)],
                  email: Annotated[str, typer.Option(
                      prompt=True, callback=validator.check_valid_email)],
                  company_name: Annotated[str, typer.Option(prompt=True)]):
    """
    Using given data to create new client by calling
    create obj from controller.
    """

    data = {"full_name": full_name, "email": email,
            "company_name": company_name}

    client, msg = controller.create_client(data, session)
    if client is None:
        print(msg)
    else:
        print(f"The new client {client.full_name} has been created")


@app.command()
@call_auth_permission("update the client.", ["trade", "admin"])
def update_client_name(key, key_val, val):
    """
    Update Client name, by choosing objects identifier field
    and the new name
    """
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="full_name", selected_cls_nb=2,
                              session=session)
        typer.echo("The user name has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the user has not been updated")


@app.command()
@call_auth_permission("update the client.", ["trade", "admin"])
def update_cl_email(key, key_val, val):
    """
    Update Client email, by choosing objects identifier field
    and the new email
    """
    updated_cl = controller.update_email(key=key, key_val=key_val,
                                         new_email=val, session=session)

    if updated_cl:
        typer.echo("The client email has been updated")
        return
    typer.echo("The client email you want to update allredy exists")
    return


@app.command()
@call_auth_permission("update the client.", ["trade", "admin"])
def update_client_company(key, key_val, val):
    """
    Update Client company name, by choosing objects identifier field
    and the new company name
    """
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="company_name", selected_cls_nb=2,
                              session=session)
        typer.echo("The client's company name has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the client has not been updated")


@app.command()
@call_auth_permission("delete an existing user.", ["admin", "trade"])
def erease_client(key, key_val):
    del_cl_conf, msg = controller.delete_obj(key=key, key_val=key_val,
                                             selected_cls_nb=2,
                                             session=session)
    typer.echo(msg)
    return del_cl_conf


"""
Contract
"""


@app.command()
@call_auth_permission("create a new contract", ["manager", "admin"])
def create_contract(client_email: Annotated[str, typer.Option(
    prompt=True, callback=validator.check_valid_email)],
                    number: Annotated[str, typer.Option(prompt=True)],
                    amount: Annotated[int, typer.Option(
                        prompt=True, callback=validator.amount_check)],
                    rest: Annotated[int, typer.Option(
                        prompt=True, callback=validator.amount_check)]):
    """
    Using given data to create new contract by calling
    create obj from controller.
    """

    data = {"number": number, "amount": amount, "rest_amount": rest}

    contract, message = controller.create_contract(data, client_email,
                                                   session=session)
    if contract is None:
        print(message)
    else:
        msg1 = f"The new contract {contract.number} "
        msg2 = f"for mr {contract.client.full_name} has been created"
        print(f" {msg1} + {msg2}")


@app.command()
@call_auth_permission("update the contract numbe.", ["manager", "admin"])
def update_cntr_nb(key, key_val, val):
    """
    Update Contract number, by choosing objects identifier field
    and the new number
    """
    obj_updated = controller.update_contract(key=key, key_val=key_val,
                                             field_name="number", new_val=val,
                                             session=session)
    if obj_updated is True:
        typer.echo("The Contract number has been updated")
        return
    typer.echo("The contract number you gave allredy exists")


@app.command()
@call_auth_permission("update the contract numbe.", ["manager", "admin"])
def update_cntr_email(key, key_val, val):
    """
    Update Contract number, by choosing objects identifier field
    and the new number
    """
    obj_updated = controller.update_contract(key=key, key_val=key_val,
                                             field_name="email", new_val=val,
                                             session=session)
    if obj_updated is True:
        typer.echo("The Contract email has been updated")
        return
    typer.echo("The client email you gave does not exist")


@app.command()
@call_auth_permission("update the rest of amount.", ["manager", "admin"])
def update_contract_rest(key, key_val, val):
    """
    Update Contract amount rest to pay, by choosing objects identifier field
    and the new number
    """
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="rest_amount", selected_cls_nb=3,
                              session=session)
        typer.echo("The contract number has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the contract has not been updated")


@app.command()
@call_auth_permission("update the contract's state.", ["manager", "admin"])
def update_contract_signed(key, key_val, val):
    """
    Update Contract state (signed or not), by choosing objects
    identifier field and the new number
    """
    if val == "True":
        val = True
    elif val == "False":
        val = False
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="sigend", selected_cls_nb=3,
                              session=session)
        typer.echo("The contract number has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the contract has not been updated")


@app.command()
@call_auth_permission("delete an existing user.",
                      ["admin", "trade", "manager"])
def erease_contract(key, key_val):
    del_c_conf, msg = controller.delete_obj(key=key, key_val=key_val,
                                            selected_cls_nb=3,
                                            session=session)
    typer.echo(msg)
    return del_c_conf


"""
Event
"""


@app.command()
@call_auth_permission("create a new event", ["trade", "admin", "support"])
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
    """
    Using given data to create new event by calling
    create obj from controller.
    """

    data = {"starting_date": starting_date, "ending_date": ending_date,
            "location": location, "atendees": atendees, "note": note}

    event, message = controller.create_event(data, contract_nb,
                                             support_email, session)

    if event is None:
        print("MESSAGE:::: ", message)
        print(message)
        return
    else:
        msg1 = f"The event of {event.starting_date} to {event.starting_date} "
        msg2 = f"for mr {event.client.full_name} has been created"
        print(f" {msg1} {msg2}")
        return


@app.command()
@call_auth_permission("update the event's starting date.",
                      ["trade", "admin", "support"])
def update_event_start(key, key_val, val):
    """
    Update event starting date, by choosing objects identifier field
    and the new starting date
    """
    new_date = datetime.strptime(val, "%Y-%m-%d").date()
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="starting_date", val=new_date,
                                    selected_cls_nb=4, session=session)

    if not updated:
        typer.echo("Error, The event starting date has not been been updated")
    typer.echo("The event starting date has been updated")


@app.command()
@call_auth_permission("update the event's ending date.",
                      ["trade", "admin", "support"])
def update_event_end(key, key_val, val):
    """
    Update event ending date, by choosing objects identifier field
    and the new ending date
    """
    new_date = datetime.strptime(val, "%Y-%m-%d").date()
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="ending_date", val=new_date,
                                    selected_cls_nb=4, session=session)

    if not updated:
        typer.echo("Error, The event ending date has not been been updated")
    typer.echo("The event ending date has been updated")


@app.command()
@call_auth_permission("update the event's location.",
                      ["trade", "admin", "support"])
def update_event_location(key, key_val, val):
    """
    Update event location, by choosing objects identifier field
    and the new location
    """
    try:
        controller.update_obj(key=key, key_val=key_val, val=val,
                              field_name="location", selected_cls_nb=4,
                              session=session)
        typer.echo("The event location has been updated")
    except Exception as e:
        typer.echo(f"Error {e} the event has not been updated")


@app.command()
@call_auth_permission("update the event's atendees number.",
                      ["trade", "admin", "support"])
def update_event_attendees(key, key_val, val):
    """
    Update event atendees number, by choosing objects identifier field
    and the new atendees number
    """
    updated = controller.update_obj(key=key, key_val=key_val,
                                    field_name="atendees", val=val,
                                    selected_cls_nb=4, session=session)

    if not updated:
        msg = "Error, The event atendees number has not been been updated"
        typer.echo(msg)
    typer.echo("The event atendees number has been updated")


@app.command()
@call_auth_permission("update the event's atendees number.",
                      ["trade", "admin"])
def erease_event(key, key_val):
    del_ev_conf, msg = controller.delete_obj(key, key_val, 4, session)
    typer.echo(msg)
    return del_ev_conf


"""
Show
"""


@app.command()
def users():
    return view_all.show_users(session)


@app.command()
def clients():
    return view_all.show_clients(session)


@app.command()
def contracts():
    return view_all.show_contracts(session)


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
    if x not in ['1', '2', '3', '4']:
        print("Plese try again and choose between the numbers 1, 2, 3 or 4")
        return
    match x:
        case '1':
            return view_all.show_contracts(session, signed=True)
        case '2':
            return view_all.show_contracts(session, signed=False)
        case '3':
            return view_all.show_contracts(session, payed=True)
        case '4':
            return view_all.show_contracts(session, payed=False)


@app.command()
def events():
    return view_all.show_events(session=session)


@app.command()
def user(email: Annotated[str, typer.Option(prompt=True)]):
    if not show.show_user(email, session):
        print(f"No user found with ID {email}.")
        raise typer.Exit(code=1)
    raise typer.Exit(code=0)


@app.command()
def client(client_email:
           Annotated[str, typer.Option(
               prompt=True, callback=validator.check_valid_email)]):

    if not show.show_client(client_email, session):
        print(f"No client found with email {client_email}.")
        raise typer.Exit(code=1)
    raise typer.Exit(code=0)


@app.command()
def contract(contract_nb: Annotated[str, typer.Option(prompt=True)]):
    if not show.show_contract(contract_nb, session):
        print(f"No contract found with number {contract_nb}.")
        raise typer.Exit(code=1)
    raise typer.Exit(code=0)


@app.command()
def event(event_id: Annotated[int, typer.Option(prompt=True)]):
    if not show.show_event(event_id, session):
        print(f"No event found with ID {event_id}.")
        raise typer.Exit(code=1)
    raise typer.Exit(code=0)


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
    # context manager
    # with gest_seesion as session:
    #     app()
    app()
