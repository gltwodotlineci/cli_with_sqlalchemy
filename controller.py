from models import User, Client, Contract, Event
from authenification import authenticate, permission_create_user, \
    permission
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.exc import NoResultFound
from datetime import datetime, timezone, timedelta
import jwt, os
from dotenv import load_dotenv
import secrets

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()


def session_obj(obj):
    session.add(obj)
    session.commit()


def create_user(name:str, email:str, password:str, role:str) -> None:
    if authenticate() is False:
        msg0 = "You are not authenticated, please login before"
        msg1 =  " you want to create a new user"
        msg = msg0 + msg1
        return False, msg

    if permission_create_user() is False:
        msg = "You have no credentials to create a new user"
        return False, msg

    user = User(name=name, email=email,
                password=password, role=role)
    return user, ""


def create_client(full_name:str, email:str,
                  company_name:str) -> None:
    if authenticate() is False:
        msg0 = "You are not authenticated, please login before"
        msg1 =  " you want to create a new client"
        msg = msg0 + msg1
        return False, msg
    
    perm, user = permission("trade")

    if perm is False:
        msg = "You have no credentials to create a new client"
        return False, msg
    client = Client(partner_id=user.id, full_name=full_name, email=email,
                    company_name=company_name)

    return client, ""


def create_contract(client_email:str, amount:int, rest:int) -> None:
    if authenticate() is False:
        msg0 = "You are not authenticated, please login before"
        msg1 =  " you want to create a contract"
        msg = msg0 + msg1
        return False, msg
    
    perm, _ = permission("support")

    if perm is False:
        msg = "You have no credentials to create a contract"
        return False, msg
    client = get_client(client_email)
    if client is None:
        msg = "The email of the client does not exists, please check again"
        return False, msg

    contract = Contract(client_id=client.id, amount=amount, rest_amount=rest)

    return contract, ""


def create_event(client_email:str, contract_nb:str, starting_date:str,
                 ending_date:str, support:str, location:str,
                 atendees:int, note:str):
    if authenticate() is False:
        msg0 = "You are not authenticated, please login before"
        msg1 =  " you want to create an event"
        msg = msg0 + msg1
        return False, msg

    perm, _ = permission("support")
    client = get_client(client_email)
    contract = get_contract(contract_nb)
    if client is None:
        msg = "The email of the client does not exists, please check again"
        return False, msg
    if contract is None:
        msg = "The contract number does not exists, please check again"
        return False, msg

    if perm is False:
        msg = "You have no credentials to create an event"
        return False, msg
    event = Event(client_id=client.id, contract_id=contract.id,
                  starting_date= starting_date, ending_date=ending_date,
                  support_contact=support, location=location,
                  atendees=atendees, note=note)
    return event, ""


def get_client(email:str):
    try:
        client = session.query(Client).filter_by(email=email).first()
        return client
    except Exception as e:
        print(f"An error occurred while retrieving the client: {e}")
        return None


def get_contract(nb_contract:str):
    try:
        contract = session.query(Contract).filter_by(
            number=nb_contract).first()
        return contract
    except Exception as e:
        print(f"An error occurred while retrieving the contract: {e}")
        return None

# search user:
# user = session.query(User).filter_by(name="Aqif").first()
# client = session.query(Client).filter_by(email="arthur@piano.fr").first()
# contract = session.query(Contract).first()
# event = session.query(Event).first()

# users = session.query(User).all()
# print("The new Contract amount is: ", event.note)

# create_usr(name="Aqif", email="aqif@kap.fr",
#            password="1234glen", role="general")

# create_client(user=user, full_name="Arthur H", email="arthur@piano.fr",
#               company_name="Piano production")

# create_contract(client=client, amount=2000, rest=0)


# create_event(client=client, contract=contract, starting_date="12-12-2025",
#                 ending_date="13-12-2025",support="Arif Teneqja",
#                 location="LA", atendees=99, note="Bring moctails colotov")



def login_usr(email:str, password) -> User or bool:

    try:
        user = session.query(User).filter_by(email=email,
                                             password=password).first()
        now = datetime.now(timezone.utc)
        payload = {"id": str(user.id),
                   "iat": now,
                   "exp": now + timedelta(minutes=45)
                   }

        secret = secrets.token_hex(8)
        token = jwt.encode(payload, key=secret, algorithm='HS256')

        with open(".env", "w") as f:
            f.write(f"SECRET={secret}\n")
            f.write(f"TOKEN={token}\n")
            f.write(f"user_id={user.id}\n")
        return user
    except NoResultFound:
        print("No user found with the provided email or password.")
        return None


def disconnect() -> None:
    load_dotenv()
    try:
        with open(".env", "w") as f:
            f.write(f"SECRET=A{0}\n")
            f.write(f"TOKEN=A1.B1.C1D{1}\n")
            f.write(f"user_id={0}\n")
        print("You have been logged out successfully.")
    except Exception as e:
        print(f"An error occurred while logging out: {e}")
        return False
