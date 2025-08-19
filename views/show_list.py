from authenitication_authorisation import call_auth_permission
import controller.controller as controller


@call_auth_permission("the users list", ["admin", "trader"])
def show_users(session):
    """
    Display a list of all users in the system.
    This function requires the user to have admin permissions.
    """
    users = controller.show_all_objects(1, session=session)

    if not users:
        print("No users found.")
        return False
    print("     ***     ***     *** ")
    for user in users:
        m1 = f"ID: {user.id}, Name: {user.name}, Email: {user.email}"
        m2 = f", Role: {user.role}"
        print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the clients list", ["trader", "admin"])
def show_clients(session):
    """
    Display a list of all clients in the system.
    """
    clients = controller.show_all_objects(2, session=session)

    if not clients:
        print("No clients found.")
        return False
    print("     ***     ***     *** ")
    for client in clients:
        m1 = f"ID: {client.id}, Name: {client.full_name}, Email: "
        m2 = f"{client.email}, Company: {client.company_name}"
        m3 = ""
        if client.last_update:
            m3 = f" updated at: {client.last_update}"
        print(f"{m1} {m2} {m3}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the contracts list", ["manager", "admin", "trader"])
def show_contracts(session, signed=None, payed=None):
    """
    Display a list of all contracts in the system.
    """
    contracts = controller.all_contracts(session=session, signed=signed,
                                         payed=payed)
    if not contracts:
        print("No contracts found.")
        return False
    print(" ")
    print("     ***     ***     *** ")

    for contract in contracts:
        msg0 = f"ID: {contract.id}, Client Name: {contract.client.full_name}"
        msg1 = f"Nb: {contract.number}, Amount: {contract.amount},"
        msg2 = f" Rest Amount: {contract.rest_amount}"
        m3 = ""
        if contract.last_update:
            m3 = f" - updated at: {contract.last_update}"
        print(f"{msg0} {msg1} {msg2}, Signed: {contract.signed} {m3}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the events list", ["trader", "support", "admin"])
def show_events(session):
    """
    Display a list of all events in the system.
    """
    events = controller.show_all_objects(4, session=session)
    if not events:
        print("No events found.")
        return False
    print("     ***     ***     *** ")
    for event in events:
        msg0 = f"ID: {event.id}, Client Name: {event.client.full_name},"
        msg1 = f"Starting Date: {event.starting_date}, Ending Date:"
        msg2 = f"{event.ending_date}, Support Contact:"
        msg3 = f"{event.user.email}, Location: {event.location},"
        msg4 = f"Attendees: {event.atendees}, Note: {event.notes}"
        print(f"{msg0} {msg1} {msg2} {msg3} {msg4}")
        print()
    print("     ***     ***     *** ")
    return True
