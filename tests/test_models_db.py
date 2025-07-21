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
    role = factory.Iterator(['admin', 'trade', 'manager', 'support'])
    # clients = factory.Faker('clients')
    # events = factory.Faker('events')

    class Meta:
        model = User
        sqlalchemy_session = test_session


class ClientFactroy(SQLAlchemyModelFactory):
    id = factory.Sequence(lambda n: '%s' % n)
    partner = factory.SubFactory(UserFactory)
    full_name = factory.Faker('full_name')
    email = factory.Faker('email')
    company_name = factory.Faker('company_name')
    creation_date = factory.Faker('creation_date')
    last_update = factory.Faker('last_update')
    # contracts = factory.Faker('client_contracts')

    class Meta:
        model = Client
        sqlalchemy_session = test_session
