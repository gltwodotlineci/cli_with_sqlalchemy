from models import User
from controller.client import ControllClient
from controller.user import ControllUser
from controller.contract import ControllContract
from controller.event import ControllEvent
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta
import jwt
import os
from dotenv import load_dotenv

# Get the SQLAlchemy engine logger

load_dotenv(dotenv_path='.env', override=True)
engine = create_engine("sqlite:///data/data.db", echo=False)
with engine.connect() as conn:
    print("  ")

Session = sessionmaker(bind=engine)
session = Session()

names = {1: "user", 2: "client", 3: "contract", 4: "event"}
controll_classes = {1: ControllUser, 2: ControllClient,
                    3: ControllContract, 4: ControllEvent}


def login_usr(email: str, password) -> User | None:

    try:
        print(" ")
        user = session.query(User).filter_by(email=email,
                                             password=password).first()
        now = datetime.now(timezone.utc)
        payload = {"id": str(user.id),
                   "iat": now,
                   "exp": now + timedelta(minutes=105)
                   }
        secret = os.getenv('SECRET')
        token = jwt.encode(payload, key=secret, algorithm='HS256')
        with open("token.txt", "w") as f:
            f.write(f"TOKEN={token}\n")
        return user
    except Exception as e:
        print(f"No user found with the provided email or password: {e}")
        return None


def disconnect() -> str:
    try:
        with open("token.txt", "w") as f:
            f.write("TOKEN=A1.B1.C1")
        return True, "You have been logged out successfully."
    except Exception as e:
        return False, f"An error occurred while logging out: {e}"


def all_contracts(signed=None, payed=None):
    contracts = ControllContract(session).all()
    if signed is None and payed is None:
        return contracts
    if signed is True:
        contracts_signed = [cont for cont in contracts if cont.sigend is True]
        return contracts_signed
    if signed is False:
        contracts_waiting = [cnt for cnt in contracts if cnt.sigend is False]
        return contracts_waiting
    if payed is True:
        payed = [cnt for cnt in contracts if cnt.rest_amount == 0]
        return payed
    if payed is False:
        non_pay = [cnt for cnt in contracts if cnt.rest_amount > 0]
        return non_pay
