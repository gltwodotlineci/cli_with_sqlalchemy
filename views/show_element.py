from authenification import call_auth_permission
from controller.controller import CreateUpdateDelete
from controller.controller_user import CrudUser
from controller.controll_client import CrudClient
from controller.controll_contract import CrudContract
from controller.controll_event import CrudEvent

@call_auth_permission("the users list", ["admin"])
def show_user(user_id):
    """
    Display a specific user by their ID.
    """
    user = CrudUser.get_user("id", user_id)
    if not user:
        print(f"No user found with ID {user_id}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {user.id}, Name: {user.name}, Email: {user.email}"
    m2 = f", Role: {user.role}"
    print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("your clients list", ["trade", "admin"])
def show_client(client_email):
    """
    Display a specific client by their email.
    """
    client = CrudClient.get_client("email", client_email)
    if client is None:
        print(f"No client found with email {client_email}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {client.id}, Name: {client.full_name}, Email: {client.email}"
    m2 = f", Company: {client.company_name}"
    print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the contracts list", ["manager", "admin"])
def show_contract(contract_nb):
    """
    Display a specific contract by its number.
    """
    contract = CrudContract.get_contract("number", contract_nb)
    # contract = CreateUpdateDelete(3).get_obj("number", contract_nb)
    if not contract:
        print(f"No contract found with number {contract_nb}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {contract.id}, Client Name: {contract.client.full_name}, "
    m2 = f"Contract Number: {contract.number}, Amount: {contract.amount}"
    print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the events list", ["trade", "support", "admin"])
def show_event(event_id: int):
    """
    Display a specific event by its ID.
    """
    event = CrudEvent.get_event("id", event_id)
    if not event:
        print(f"No event found with ID {event_id}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {event.id}, Client Name: {event.client.full_name},"
    m2 = f"Starting Date: {event.starting_date}, Ending Date: "
    m3 = f"{event.ending_date}, Support Contact: {event.user.email}, Location"
    m4 = f" : {event.location}, Attendees: {event.atendees},"
    m5 = f" Note: {event.note}"
    print(f"{m1} {m2} {m3} {m4} {m5}")
    print("     ***     ***     *** ")
    return True
