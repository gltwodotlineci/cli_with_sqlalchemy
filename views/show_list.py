from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Client, Contract, Event
from authenification import authenticate, permission

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()

def show_clients():
    if authenticate() is False:
        print("You are not authenticated.")
        return False
    perm, _ = permission("trade")
    if perm is False:
        print("You have no credentials to view clients.")
        return False
    clients = session.query(Client).all()
    print("     ***     ***     *** ")
    for client in clients:
        print(f"ID: {client.id}, Name: {client.full_name}, Email: {client.email}, Company: {client.company_name}")
    print("     ***     ***     *** ")


def show_contracts():
    if authenticate() is False:
        print("You are not authenticated.")
        return False
    perm, _ = permission("manager")
    if perm is False:
        print("You have no credentials to look the contracts.")
        return False
    contracts = session.query(Contract).all()
    print("     ***     ***     *** ")
    for contract in contracts:
        print(f"NB: {contract.number}, Client Name: {contract.client.full_name}, Amount: {contract.amount}, Rest Amount: {contract.rest_amount}")#, Signed: {contract.signed}")
    print("     ***     ***     *** ")

def show_events():
    events = session.query(Event).all()
    print("     ***     ***     *** ")
    for event in events:
        print(f"ID: {event.id}, Client Name: {event.client.full_name}, Starting Date: {event.starting_date}, Ending Date: {event.ending_date}, Support Contact: {event.support_contact}, Location: {event.location}, Attendees: {event.atendees}, Note: {event.note}")
    print("     ***     ***     *** ")
