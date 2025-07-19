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


def test_create_user_in_temp_db(test_session):
    UserFactory._meta.sqlalchemy_session = test_session
    user = UserFactory.create()

    db_user = test_session.query(User).filter_by(id=user.id).first()
    assert db_user is not None
    assert db_user.name == user.name

