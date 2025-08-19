import factory

from models import Base, User, Client, Contract, Event
import pytest

from sqlalchemy.orm import sessionmaker
from factory.alchemy import SQLAlchemyModelFactory
from sqlalchemy import create_engine


@pytest.fixture(scope='function')
def test_session():
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


class UserFactory(SQLAlchemyModelFactory):
    id = factory.Sequence(lambda n: '%s' % n)
    name = factory.Faker('name')
    email = factory.Faker('email')
    password = factory.Faker('password')
    role = factory.Iterator(['admin', 'trader', 'manager', 'support'])

    class Meta:
        model = User
        sqlalchemy_session = test_session


class ClientFactory(SQLAlchemyModelFactory):
    id = factory.Sequence(lambda n: '%s' % n)
    user = factory.SubFactory(UserFactory)
    full_name = factory.Faker('name')
    email = factory.Faker('email')
    company_name = factory.Faker('company')
    cration_date = factory.Faker('date_time_this_decade')
    last_update = factory.Faker('date_time_this_decade')

    class Meta:
        model = Client
        sqlalchemy_session = test_session


class ContractFactory(SQLAlchemyModelFactory):
    id = factory.Sequence(lambda n: '%s' % n)
    client = factory.SubFactory(ClientFactory)
    number = factory.Faker('lexify', text='????')
    date = factory.Faker('date_time_this_decade')
    amount = factory.Faker('pyint', min_value=1, max_value=1000000)
    rest_amount = factory.Faker('pyint', min_value=1, max_value=1000000)
    signed = factory.LazyFunction(lambda: False)

    class Meta:
        model = Contract
        sqlalchemy_session = test_session


class EventFactory(SQLAlchemyModelFactory):
    id = factory.Sequence(lambda n: "%s" % n)
    client = factory.SubFactory(ClientFactory)
    contract = factory.SubFactory(ContractFactory)
    user = factory.SubFactory(UserFactory)
    starting_date = factory.Faker('date_time_this_decade')
    ending_date = factory.Faker('date_time_this_decade')
    location = factory.Faker('word')
    atendees = factory.Faker('pyint')
    notes = factory.Faker('word')

    class Meta:
        model = Event
        sqlalchemy_session = test_session
