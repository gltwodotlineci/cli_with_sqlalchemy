from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from controller.controll_show import verify_authentication_permission, \
    send_objects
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
    users = send_objects(User)
    if not users:
        print("No users found.")
        return False
    print("     ***     ***     *** ")
    for user in users:
        print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}, Role: {user.role}")
    print("     ***     ***     *** ")

def show_clients():
    msg = verify_authentication_permission("the clients list",
                                           ["trade", "admin"])
    if msg is not None:
        print(msg)
        return False
    clients = send_objects(Client)
    if not clients:
        print("No clients found.")
        return False
    print("     ***     ***     *** ")
    for client in clients:
        print(f"ID: {client.id}, Name: {client.full_name}, Email: {client.email}, Company: {client.company_name}")
    print("     ***     ***     *** ")


def show_contracts():
    msg = verify_authentication_permission("the contracts list",
                                           ["manager", "admin"])
    if msg is not None:
        print(msg)
        return False
    contracts = send_objects(Contract)
    if not contracts:
        print("No contracts found.")
        return False
    print("     ***     ***     *** ")
    for contract in contracts:
        print(f"NB: {contract.number}, Client Name: {contract.client.full_name}, Amount: {contract.amount}, Rest Amount: {contract.rest_amount}")#, Signed: {contract.signed}")
    print("     ***     ***     *** ")


def show_events():
    msg = verify_authentication_permission("the events list",
                                           ["support", "admin"])
    if msg is not None:
        print(msg)
        return False
    events = send_objects(Event)
    if not events:
        print("No events found.")
        return False
    print("     ***     ***     *** ")
    for event in events:
        print(f"ID: {event.id}, Client Name: {event.client.full_name}, Starting Date: {event.starting_date}, Ending Date: {event.ending_date}, Support Contact: {event.support_contact}, Location: {event.location}, Attendees: {event.atendees}, Note: {event.note}")
    print("     ***     ***     *** ")
