from authenitication_authorisation import call_auth_permission
import controller.controller as controller


@call_auth_permission("the users list", ["admin"])
def show_user(email, session):
    """
    Display a specific user by their ID.
    """
    user = controller.show_element("email", email, 1, session)
    if not user:
        print(f"No user found with the email {email}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {user.id}, Name: {user.name}, Email: {user.email}"
    m2 = f", Role: {user.role}"
    print(f"{m1} {m2}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("your clients list", ["trader", "admin"])
def show_client(client_email, session):
    """
    Display a specific client by their email.
    """
    client = controller.show_element("email", client_email, 2, session)
    if client is None:
        print(f"No client found with email {client_email}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {client.id}, Name: {client.full_name}, Email: {client.email}"
    m2 = f", Company: {client.company_name}"
    m3 = ""
    if client.last_update:
        m3 = f" updated at: {client.last_update}"
    print(f"{m1} {m2} {m3}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the contracts list", ["manager", "admin"])
def show_contract(contract_nb, session):
    """
    Display a specific contract by its number.
    """
    contract = controller.show_element("number", contract_nb, 3, session)
    if not contract:
        print(f"No contract found with number {contract_nb}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {contract.id}, Client Name: {contract.client.full_name}, "
    m2 = f"Contract Number: {contract.number}, Amount: {contract.amount}"
    m3 = ""
    if contract.last_update:
        m3 = f" - updated at: {contract.last_update}"
    print(f"{m1} {m2} {m3}")
    print("     ***     ***     *** ")
    return True


@call_auth_permission("the events list", ["trader", "support", "admin"])
def show_event(event_id: int, session):
    """
    Display a specific event by its ID.
    """
    event = controller.show_element("id", event_id, 4, session)
    if not event:
        print(f"No event found with ID {event_id}.")
        return False
    print("     ***     ***     *** ")
    m1 = f"ID: {event.id}, Client Name: {event.client.full_name},"
    m2 = f"Starting Date: {event.starting_date}, Ending Date: "
    m3 = f"{event.ending_date}, Support Contact: {event.user.email}, Location"
    m4 = f" : {event.location}, Attendees: {event.atendees},"
    m5 = f" Note: {event.notes}"
    print(f"{m1} {m2} {m3} {m4} {m5}")
    print("     ***     ***     *** ")
    return True
