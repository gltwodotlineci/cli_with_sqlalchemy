from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from controller.controll_show import verify_authentication_permission, \
    get_objects
from models import Client, Contract, Event, User

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()


def show_users():
    msg = verify_authentication_permission("the users list",
                                           ["admin"])
    if msg is not None:
        print(msg)
        return False
    users = get_objects(User)
    if not users:
        print("No users found.")
        return False
    print("     ***     ***     *** ")
    for user in users:
        m1 = f"ID: {user.id}, Name: {user.name}, Email: {user.email}"
        m2 = f", Role: {user.role}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")


def show_clients():
    msg = verify_authentication_permission("the clients list",
                                           ["trade", "admin"])
    if msg is not None:
        print(msg)
        return False
    clients = get_objects(Client)
    if not clients:
        print("No clients found.")
        return False
    print("     ***     ***     *** ")
    for client in clients:
        m1 = f"ID: {client.id}, Name: {client.full_name}, Email: "
        m2 = f"{client.email}, Company: {client.company_name}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")


def show_contracts():
    msg = verify_authentication_permission("the contracts list",
                                           ["manager", "admin"])
    if msg is not None:
        print(msg)
        return False
    contracts = get_objects(Contract)
    if not contracts:
        print("No contracts found.")
        return False
    print("     ***     ***     *** ")
    for contract in contracts:
        msg0 = f"ID: {contract.id}, Client Name: "
        msg1 = f" {contract.client.full_name}, Amount: {contract.amount},"
        msg2 = f" Rest Amount: {contract.rest_amount}, Starting Date: "
        m3 = f"{contract.starting_date}, Ending Date: {contract.ending_date}"
        print(f"{msg0} {msg1} {msg2} {m3}")
        m2_0 = f"NB: {contract.number}, Client Name: "
        m2_1 = f"{contract.client.full_name}, Amount: {contract.amount},"
        print(f"{m2_0} {m2_1}, Rest Amount: {contract.rest_amount}")
    print("     ***     ***     *** ")


def show_events():
    msg = verify_authentication_permission("the events list",
                                           ["trade", "support", "admin"])
    if msg is not None:
        print(msg)
        return False
    events = get_objects(Event)
    if not events:
        print("No events found.")
        return False
    print("     ***     ***     *** ")
    for event in events:
        msg0 = f"ID: {event.id}, Client Name: {event.client.full_name},"
        msg1 = f"Starting Date: {event.starting_date}, Ending Date:"
        msg2 = f"{event.ending_date}, Support Contact:"
        msg3 = f"{event.support_contact}, Location: {event.location},"
        msg4 = f"Attendees: {event.atendees}, Note: {event.note}"
        print(f"{msg0} {msg1} {msg2} {msg3} {msg4}")
    print("     ***     ***     *** ")
