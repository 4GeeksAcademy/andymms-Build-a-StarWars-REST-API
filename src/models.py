from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'user'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(30), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)
    favorites: Mapped[list['Favorite']] = relationship(back_populates='user')

    def __repr__(self):
        return f'{self.email}'

    def serialize(self):
        return {
            'id': self.id,
            'email': self.email,
            'is_active': self.is_active
        }


class GenderEnum(enum.Enum):
    MALE = 'male'
    FEMALE = 'female'
    DROID = 'droid'


class Character(db.Model):
    __tablename__ = 'character'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    gender: Mapped[GenderEnum] = mapped_column(
        db.Enum(GenderEnum), nullable=False)
    favorite_by: Mapped[list['Favorite']] = relationship(
        back_populates='character')

    def __repr__(self):
        return f'{self.name}'

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
            'height': self.height,
            'gender': self.gender.value,
            'favorite_by': [fav.user.email for fav in self.favorite_by]
        }


class Planet(db.Model):
    __tablename__ = 'planet'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), nullable=False)
    population: Mapped[int] = mapped_column(Integer, nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    climate: Mapped[str] = mapped_column(String(50), nullable=False)
    favorite_by: Mapped[list['Favorite']] = relationship(
        back_populates='planet')

    def __repr__(self):
        return f'{self.name}'

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
            'population': self.population,
            'size': self.size,
            'climate': self.climate,
            'favorite_by': [fav.user.email for fav in self.favorite_by]
        }


class Starship(db.Model):
    __tablename__ = 'starship'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), nullable=False)
    cost_in_credits: Mapped[int] = mapped_column(Integer, nullable=False)
    speed: Mapped[int] = mapped_column(Integer, nullable=False)
    favorite_by: Mapped[list['Favorite']] = relationship(
        back_populates='starship')

    def __repr__(self):
        return f'{self.name}'

    def serialize(self):
        return {
            'id': self.id,
            'name': self.name,
            'cost_in_credits': self.cost_in_credits,
            'speed': self.speed,
            'favorite_by': [fav.user.email for fav in self.favorite_by]
        }


class Favorite(db.Model):
    __tablename__ = 'favorite'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    character_id: Mapped[int] = mapped_column(
        ForeignKey('character.id'), nullable=True)
    planet_id: Mapped[int] = mapped_column(
        ForeignKey('planet.id'), nullable=True)
    starship_id: Mapped[int] = mapped_column(
        ForeignKey('starship.id'), nullable=True)

    user: Mapped['User'] = relationship(back_populates='favorites')
    character: Mapped['Character'] = relationship(back_populates='favorite_by')
    planet: Mapped['Planet'] = relationship(back_populates='favorite_by')
    starship: Mapped['Starship'] = relationship(back_populates='favorite_by')

    def __repr__(self):
        return f'{self.user.email}'
