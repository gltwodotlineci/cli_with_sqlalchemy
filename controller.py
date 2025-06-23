from models import User, Base, Client, Contract, Event
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.exc import NoResultFound
import jwt, secrets

engine = create_engine("sqlite:///data/data.db", echo=True)
Session = sessionmaker(bind=engine)
session = Session()

# Creating first user:
def create_usr(name:str, email:str, password:str, role:str) -> None:
    user = User(name=name, email=email,
                password=password, role=role)
    session.add(user)
    session.commit()


def create_client(user:User, full_name:str, email:str,
                  company_name:str) -> None:
    client = Client(partner_id=user.id, full_name=full_name, email=email,
                    company_name=company_name)
    session.add(client)
    session.commit()


def create_contract(client:Client, amount:int, rest:int) -> None:
    contract = Contract(client_id=client.id, amount=amount, rest_amount=rest)
    session.add(contract)
    session.commit()


def create_event(client:Client, contract:Contract, starting_date:str,
                 ending_date:str, support:str, location:str,
                 atendees:int, note:str):
    event = Event(client_id=client.id, contract_id=contract.id,
                  starting_date= starting_date, endind_date=ending_date,
                  support_contact=support, location=location,
                  atendees=atendees, note=note)
    session.add(event)
    session.commit()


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



def login_usr(email:str, password:str):

    try:
        user = session.query(User).filter_by(email=email,
                                             password=password).first()
        payload = {"id": str(user.id),
                   "email": user.email
                   }
        secret = secrets.token_hex(8)
        token = jwt.encode(payload, key=secret, algorithm='HS256')
        # jwt.decode(token, key='my_super_secret', algorithms=['HS256', ])
        with open(".env", "w") as f:
            f.write(f"secret={secret}\n")
            f.write(f"token={token}\n")
            f.write(f"user_id={user.id}\n")
        return user
    except NoResultFound:
        return False
# 8fd5280b4eebdfa8