from sqlalchemy import Column, Integer, String
from app.extensions import db

class Proveedor(db.Model):
    __tablename__ = "proveedor"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False, unique=True)
    contacto = Column(String(100), nullable=True)
    telefono = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)

    def __repr__(self):
        return self.nombre
