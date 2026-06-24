from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.extensions import db

class Producto(db.Model):
    __tablename__ = "producto"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(150), nullable=False, unique=True)
    descripcion = Column(String(500), nullable=True)
    precio = Column(Float, nullable=False, default=0.0)
    stock = Column(Integer, nullable=False, default=0)
    
    categoria_id = Column(Integer, ForeignKey("categoria.id"), nullable=False)
    categoria = relationship("Categoria", backref="productos")

    proveedor_id = Column(Integer, ForeignKey("proveedor.id"), nullable=False)
    proveedor = relationship("Proveedor", backref="productos")

    def __repr__(self):
        return self.nombre
