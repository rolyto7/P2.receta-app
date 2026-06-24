from flask_appbuilder import ModelView
from flask_appbuilder.models.sqla.interface import SQLAInterface
from app.models.cliente import Cliente

class ClienteView(ModelView):
    datamodel = SQLAInterface(Cliente)
    list_columns = ['nombre', 'email', 'telefono', 'direccion']
    add_columns = ['nombre', 'email', 'telefono', 'direccion']
    edit_columns = ['nombre', 'email', 'telefono', 'direccion']
    show_columns = ['id', 'nombre', 'email', 'telefono', 'direccion']
