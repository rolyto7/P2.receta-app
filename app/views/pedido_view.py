from flask_appbuilder import CompactCRUDMixin, ModelView
from flask_appbuilder.models.sqla.interface import SQLAInterface
from app.models.pedido import Pedido
from app.models.detalle_pedido import DetallePedido

class DetallePedidoView(CompactCRUDMixin, ModelView):
    datamodel = SQLAInterface(DetallePedido)
    list_columns = ['producto.nombre', 'cantidad', 'precio_unitario']
    add_columns = ['producto', 'cantidad', 'precio_unitario']
    edit_columns = ['producto', 'cantidad', 'precio_unitario']

class PedidoView(ModelView):
    datamodel = SQLAInterface(Pedido)
    related_views = [DetallePedidoView]
    list_columns = ['id', 'cliente.nombre', 'fecha', 'estado', 'total']
    add_columns = ['cliente', 'fecha', 'estado', 'total']
    edit_columns = ['cliente', 'fecha', 'estado', 'total']
    show_columns = ['id', 'cliente.nombre', 'fecha', 'estado', 'total']
