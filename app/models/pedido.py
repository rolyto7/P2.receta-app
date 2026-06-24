from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.extensions import db

class Pedido(db.Model):
    __tablename__ = "pedido"
    id = Column(Integer, primary_key=True)
    cliente_id = Column(Integer, ForeignKey("cliente.id"), nullable=False)
    cliente = relationship("Cliente", backref="pedidos")
    
    fecha = Column(DateTime, default=datetime.utcnow, nullable=False)
    estado = Column(String(50), nullable=False, default="Pendiente") # Pendiente, Enviado, Entregado
    total = Column(Float, nullable=False, default=0.0)

    detalles = relationship("DetallePedido", back_populates="pedido", cascade="all, delete-orphan")

    def __repr__(self):
        return f"Pedido #{self.id} - {self.cliente.nombre} ({self.estado})"
