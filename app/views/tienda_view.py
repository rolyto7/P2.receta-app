from flask_appbuilder import BaseView, expose
from app.extensions import db
from app.models.producto import Producto
from app.models.categoria import Categoria

class TiendaPublicaView(BaseView):
    route_base = "/tienda"

    @expose("/")
    @expose("/categoria/<int:cat_id>")
    def list(self, cat_id=None):
        categorias = db.session.query(Categoria).all()
        if cat_id:
            productos = db.session.query(Producto).filter_by(categoria_id=cat_id).all()
            cat_sel = db.session.query(Categoria).get(cat_id)
            nombre_cat = cat_sel.nombre if cat_sel else "Todos"
        else:
            productos = db.session.query(Producto).all()
            nombre_cat = "Todos"
            
        return self.render_template(
            "tienda_publica.html",
            categorias=categorias,
            productos=productos,
            nombre_cat=nombre_cat,
            cat_id=cat_id
        )
