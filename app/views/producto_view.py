from flask_appbuilder import ModelView
from flask_appbuilder.models.sqla.interface import SQLAInterface
from app.models.producto import Producto

class ProductoView(ModelView):
    datamodel = SQLAInterface(Producto)
    list_columns = ['nombre', 'categoria.nombre', 'proveedor.nombre', 'precio', 'stock']
    add_columns = ['nombre', 'descripcion', 'precio', 'stock', 'categoria', 'proveedor']
    edit_columns = ['nombre', 'descripcion', 'precio', 'stock', 'categoria', 'proveedor']
    show_columns = ['id', 'nombre', 'descripcion', 'precio', 'stock', 'categoria.nombre', 'proveedor.nombre']
