import enum

from dotenv import load_dotenv
import os
from typing import List
from sqlalchemy import create_engine, URL, String, LargeBinary, Integer, MetaData, TIMESTAMP, ForeignKey, Enum, Numeric, \
    Date, PrimaryKeyConstraint, func, DateTime
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, annotations, validates, relationship
load_dotenv()

connection_string = URL.create(
"mysql+mysqldb",
    port = os.getenv("DB_PORT"),
    password = os.getenv("DB_PASSWORD"),
    host = os.getenv("DB_HOST"),
    username = os.getenv("DB_USERNAME"),
    database = os.getenv("DB_NAME")
)

engine = create_engine(connection_string, echo=True)
metadata_obj = MetaData()

class Base(DeclarativeBase):
    metadata = metadata_obj
    annotations = {}

PROFILE_IMAGE_SIZE = 2*1024*1024

class EventState(enum.Enum):
    SCHEDULED="Scheduled"
    CANCELLED="Cancelled"
    COMPLETED="Completed"

class Administrator(Base):

    __tablename__ = "administrator"

    admin_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(45), nullable=False)
    description: Mapped[str] = mapped_column(String(450), nullable=False)
    certificate: Mapped[LargeBinary] = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))
    profile_image: Mapped[LargeBinary] = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))

    events: Mapped[List['Events']] = relationship(back_populates="administrator")

class Events(Base):

    __tablename__ = "events"
    event_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(45), nullable=False)
    description: Mapped[str] = mapped_column(String(1200), nullable=True)
    location: Mapped[str] = mapped_column(String(45), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=True)
    event_date: Mapped[Date] = mapped_column(Date)
    event_time: Mapped[DateTime] = mapped_column(DateTime)
    hosted_by: Mapped[int] = mapped_column(Integer, ForeignKey("administrator.admin_id"))
    status: Mapped[EventState] = mapped_column(Enum(EventState))

    administrator: Mapped['Administrator'] = relationship(back_populates="events")
    registration: Mapped['Registration'] = relationship(back_populates="events")

class Registration(Base):
    __tablename__ = "registration"
    reg_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(Integer, ForeignKey("events.event_id"), nullable=False)
    attendee_id: Mapped[int] = mapped_column(Integer, ForeignKey('attendees.attendee_id'), nullable=False)
    registered_at: Mapped[Date] = mapped_column(Date)

    events: Mapped['Events'] = relationship(back_populates="registration")
    attendees: Mapped['Attendee'] = relationship(back_populates="registration")

class Attendee(Base):
    __tablename__ = "attendees"
    attendee_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fullname: Mapped[str] = mapped_column(String(45), nullable=False)
    email: Mapped[str] = mapped_column(String(25), unique=True)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)

    @validates("email")
    def validate_email(self, key, address):
        if "@" not in address:
            raise ValueError("Invalid email addresss")
        return address

    registration: Mapped[List['Registration']] = relationship(back_populates="attendee", cascade="all, delete-orphan")

Base.metadata.create_all(engine)