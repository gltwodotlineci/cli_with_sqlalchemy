from models import Client, Event
from authenitication_authorisation import verify_authentication_permission
from controller.controll_show import get_my_clients_or_events, get_my_contracts


def show_my_clients():
    """
    Display the clients associated with the logged-in user.
    """
    msg = verify_authentication_permission("your clients list",
                                           ["trade", "admin"])
    if msg is not None:
        print(msg)
        return False
    clients = get_my_clients_or_events(Client)
    if not clients:
        print("You have no clients.")
        return False
    print("     ***     ***     *** ")
    for client in clients:
        m1 = f"ID: {client.id}, Name: {client.full_name}, Email: "
        m2 = f"{client.email}, Company: {client.company_name}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


def show_my_contracts():
    """
    Display the contracts associated with the logged-in user.
    """
    msg = verify_authentication_permission("your contracts list",
                                           ["manager", "admin"])
    if msg is not None:
        print(msg)
        return False
    contracts = get_my_contracts()
    if not contracts:
        print("You have no contracts.")
        return False
    print("     ***     ***     *** ")
    for contract in contracts:
        m1 = f"ID: {contract.id}, Client Name: {contract.client.full_name}, "
        m2 = f"Number: {contract.number}, Amount: {contract.amount},"
        m3 = f" Rest Amount: {contract.rest_amount}"
        print(f"{m1} {m2} {m3}")
    print("     ***     ***     *** ")
    return True


def show_my_events():
    """
    Display the events associated with the logged-in user.
    """
    msg = verify_authentication_permission("your events list",
                                           ["trade", "admin"])
    if msg is not None:
        print(msg)
        return False
    events = get_my_clients_or_events(Event)
    if not events:
        print("You have no events.")
        return False
    print("     ***     ***     *** ")
    for event in events:
        m1 = f"ID: {event.id}, Name: {event.name}, Date: {event.date}, "
        m2 = f"Location: {event.location}, Description: {event.description}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True
