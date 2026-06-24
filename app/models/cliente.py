from sqlalchemy import Column, Integer, String
from app.extensions import db

class Cliente(db.Model):
    __tablename__ = "cliente"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    telefono = Column(String(50), nullable=True)
    direccion = Column(String(255), nullable=True)

    def __repr__(self):
        return self.nombre
