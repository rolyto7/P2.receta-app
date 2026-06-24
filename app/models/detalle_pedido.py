from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.extensions import db

class DetallePedido(db.Model):
    __tablename__ = "detalle_pedido"
    id = Column(Integer, primary_key=True)
    pedido_id = Column(Integer, ForeignKey("pedido.id"), nullable=False)
    pedido = relationship("Pedido", back_populates="detalles")

    producto_id = Column(Integer, ForeignKey("producto.id"), nullable=False)
    producto = relationship("Producto")

    cantidad = Column(Integer, nullable=False, default=1)
    precio_unitario = Column(Float, nullable=False)

    def __repr__(self):
        return f"{self.cantidad}x {self.producto.nombre}"
