from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, \
    DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Event(Base):
    __tablename__ = "event"
    """
    The event class that will help creating of a new event
    Attributes:
        id: Identification for the event obect
        client_id: FK of client
        contract_id: FK of contract
        user_id: FK of the user that will be a support for the event
        starting_date: starting date of the event
        ending_date: ending date of the event
        location: address where the event will take place
        atendees: number of maximal atendees for the event
        notes: additional information
    """
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'))
    contract_id = Column(Integer, ForeignKey('contract.id'))
    user_id = Column(Integer, ForeignKey('user.id'))
    starting_date = Column(DateTime, nullable=False)
    ending_date = Column(DateTime, nullable=False)
    location = Column(String, nullable=False)
    atendees = Column(Integer, nullable=False)
    notes = Column(String)
    client = relationship('Client')
    contract = relationship('Contract')
    user = relationship('User')


class Contract(Base):
    __tablename__ = 'contract'
    """
    The class that will be used to crete a new contract object
    Attributes:
        id: Identification for the event obect
        client_id: FK of client
        date: date when the contract was created
        amount: the amount cost of the contracted event
        rest_amount: the rest of amount to pay for the event
        signed: notification if the contract was signed or not
        last_update: Date when the contract is pudated
        """
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'))
    number = Column(String, nullable=False)
    date = Column(DateTime, default=datetime.utcnow, nullable=False)
    amount = Column(Integer, nullable=False)
    rest_amount = Column(Integer)
    signed = Column(Boolean, default=False, nullable=False)
    last_update = Column(DateTime)
    event = relationship(Event, backref="contracts")
    client = relationship('Client')


class Client(Base):
    __tablename__ = 'client'
    """
    The class that will be used to crete a new client object
    Attributes:
        id: Identification for the client obect
        trader_id: FK of user
        full_name: clients first name and last name
        email: client or company email
        company_name: the company's name
        cration_date: date when the client is created
        last_update: the last update of the client
    """
    id = Column(Integer, primary_key=True)
    trader_id = Column(Integer, ForeignKey('user.id'))
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    company_name = Column(String, nullable=False)
    cration_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_update = Column(DateTime)
    contracts = relationship(Contract, backref="client_contracts")
    events = relationship(Event, backref="client_evs")
    user = relationship('User')


class User(Base):
    __tablename__ = 'user'
    """
    The class that will be used to crete a new user wich might be
    an admin, trader, support or manager.
    Attributes:
        id: Identification for the client obect
        name: username
        email: the suers email
        password: the password that will be needed for user's identification
        role: The user's role that will give him acces
    """
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)
    clients = relationship(Client, backref="users")
    events = relationship(Event, backref="event_supports")

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'manager', 'trader', 'support')",
            name="check_user_role",
        ),
    )
