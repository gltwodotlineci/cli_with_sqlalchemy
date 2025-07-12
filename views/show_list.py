from authenification import call_auth_permission
from controller.controller import all_contracts
from controller.controller import CreateUpdateDelete
from controller.controller_user import CrudUser
from controller.controll_client import CrudClient
from controller.controll_contract import CrudContract


@call_auth_permission("the users list", ["admin"])
def show_users():
    """
    Display a list of all users in the system.
    This function requires the user to have admin permissions.
    """
    users = CrudUser.all_users()

    if not users:
        print("No users found.")
        return False
    print("     ***     ***     *** ")
    for user in users:
        m1 = f"ID: {user.id}, Name: {user.name}, Email: {user.email}"
        m2 = f", Role: {user.role}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")


@call_auth_permission("the clients list", ["trade", "admin"])
def show_clients():
    """
    Display a list of all clients in the system.
    """
    clients = CrudClient.all_clients()

    if not clients:
        print("No clients found.")
        return False
    print("     ***     ***     *** ")
    for client in clients:
        m1 = f"ID: {client.id}, Name: {client.full_name}, Email: "
        m2 = f"{client.email}, Company: {client.company_name}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")


@call_auth_permission("the contracts list", ["manager", "admin"])
def show_contracts(signed=None, payed=None):
    """
    Display a list of all contracts in the system.
    """
    contracts = CrudContract.all_contracts()
    if not contracts:
        print("No contracts found.")
        return False
    print(" ")
    print("     ***     ***     *** ")
    for contract in contracts:
        msg0 = f"ID: {contract.id}, Client Name: {contract.client.full_name}"
        msg1 = f"Nb: {contract.number}, Amount: {contract.amount},"
        msg2 = f" Rest Amount: {contract.rest_amount}"
        print(f"{msg0} {msg1} {msg2}, Signed: {contract.sigend}")
    print("     ***     ***     *** ")


@call_auth_permission("the events list", ["trade", "support", "admin"])
def show_events():
    """
    Display a list of all events in the system.
    """
    events = CreateUpdateDelete(4).all_obj()
    if not events:
        print("No events found.")
        return False
    print("     ***     ***     *** ")
    for event in events:
        msg0 = f"ID: {event.id}, Client Name: {event.client.full_name},"
        msg1 = f"Starting Date: {event.starting_date}, Ending Date:"
        msg2 = f"{event.ending_date}, Support Contact:"
        msg3 = f"{event.user.email}, Location: {event.location},"
        msg4 = f"Attendees: {event.atendees}, Note: {event.note}"
        print(f"{msg0} {msg1} {msg2} {msg3} {msg4}")
        print()
    print("     ***     ***     *** ")
