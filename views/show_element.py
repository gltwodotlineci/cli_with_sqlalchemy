from controller.controll_show import get_object, call_auth_permission
from models import User, Client, Contract, Event
import sentry_sdk

sentry_sdk.init(
    dsn="https://a740a4400527f2aa11ab2c38dea0d88f@o4509600772194305.ingest.de.sentry.io/4509600775471184",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
)

@call_auth_permission("the users list", ["admin"])
def show_user(user_id):
    """
    Display a specific user by their ID.
    """
    # msg = verify_authentication_permission("the users list",
    #                                        ["admin"])
    # if msg is not None:
    #     print(msg)
    #     return False
    user = get_object(User, user_id, ref_field="id")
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
    # msg = verify_authentication_permission("the clients list",
    #                                        ["trade", "admin"])
    # if msg is not None:
    #     print(msg)
    #     return False
    client = get_object(Client, client_email, ref_field="email")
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
    contract = get_object(Contract, contract_nb, ref_field="number")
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
    event = get_object(Event, event_id, ref_field="id")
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
