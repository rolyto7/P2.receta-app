from flask_appbuilder import ModelView
from flask_appbuilder.models.sqla.interface import SQLAInterface
from app.models.proveedor import Proveedor

class ProveedorView(ModelView):
    datamodel = SQLAInterface(Proveedor)
    list_columns = ['nombre', 'contacto', 'telefono', 'email']
    add_columns = ['nombre', 'contacto', 'telefono', 'email']
    edit_columns = ['nombre', 'contacto', 'telefono', 'email']
    show_columns = ['id', 'nombre', 'contacto', 'telefono', 'email']
