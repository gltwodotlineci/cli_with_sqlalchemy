from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, \
	DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Event(Base):
	__tablename__ = "event"

	id = Column(Integer, primary_key=True)
	client_id = Column(Integer, ForeignKey('client.id'))
	contract_id = Column(Integer, ForeignKey('contract.id'))
	user_id = Column(Integer, ForeignKey('user.id'))
	starting_date = Column(DateTime, nullable=False)
	ending_date = Column(DateTime, nullable=False)
	location = Column(String, nullable=False)
	atendees = Column(Integer, nullable=False)
	note = Column(String)
	client = relationship('Client')
	contract = relationship('Contract')
	user = relationship('User')


class Contract(Base):
	__tablename__ = 'contract'

	id = Column(Integer, primary_key=True)
	client_id = Column(Integer, ForeignKey('client.id'))
	number = Column(String, nullable=False)
	date = Column(DateTime, default=datetime.utcnow, nullable=False)
	amount = Column(Integer, nullable=False)
	rest_amount = Column(Integer)
	sigend = Column(Boolean, default=False, nullable=False)
	event = relationship(Event, backref="contracts")
	client = relationship('Client')


class Client(Base):
	__tablename__ = 'client'

	id = Column(Integer, primary_key=True)
	partner_id = Column(Integer, ForeignKey('user.id'))
	full_name = Column(String, nullable=False)
	email = Column(String, nullable=False)
	company_name = Column(String, nullable=False)
	cration_date = Column(DateTime, default=datetime.utcnow, nullable=False)
	last_update = Column(DateTime)
	contracts = relationship(Contract, backref="client_contracts")
	events = relationship(Event, backref="client_evs")
	user = relationship('User')


class User(Base):
	__tablename__ = 'user'

	id = Column(Integer, primary_key=True)
	name = Column(String, nullable=False)
	email = Column(String, nullable=False, unique=True)
	password = Column(String, nullable=False)
	role = Column(String, nullable=False)
	clients = relationship(Client, backref="users")
	events = relationship(Event, backref="event_supports")

	__table_args__ = (
		CheckConstraint(
			"role IN ('admin', 'manager', 'trade', 'support')",
			name="check_user_role"
		),
	)
