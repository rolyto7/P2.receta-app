from flask import current_app, render_template, request
from flask_appbuilder import BaseView, expose, has_access
from . import appbuilder, db

"""
    Create your Model based REST API::

    class MyModelApi(ModelRestApi):
        datamodel = SQLAInterface(MyModel)

    appbuilder.add_api(MyModelApi)


    Create your Views::


    class MyModelView(ModelView):
        datamodel = SQLAInterface(MyModel)


    Next, register your Views on create_app Flask factory::


    appbuilder.add_view(
        MyModelView,
        "My View",
        icon="fa-folder-open-o",
        category="My Category",
        category_icon='fa-envelope'
    )
"""

"""
    Application wide 404 error handler
"""

@current_app.errorhandler(404)
def page_not_found(e):
    return (
        render_template(
            "404.html", base_template=appbuilder.base_template, appbuilder=appbuilder
        ),
        404,
    )

class ConsultaIngredientes(BaseView):
    route_base = "/consultas"

    @expose("/ingredientes", methods=['GET', 'POST'])
    @has_access
    def listar(self):
        # 1. Traer todas las categorías para el select
        categorias = db.session.execute(
            db.text("SELECT id, nombre FROM categoria ORDER BY nombre")
        ).fetchall()

        # 2. Capturar la categoría seleccionada (request.values captura GET y POST)
        seleccionado = request.values.get('cat_id')

        # 3. Lógica: Si seleccionó categoría filtra; si no, trae todos.
        if seleccionado and seleccionado != "" and seleccionado != "None":
            # Filtrar por categoría (el ingrediente tiene su propia columna categoria_id)
            # NOTA: se descarta el join con receta/receta_ingrediente porque
            # la categoría está relacionada directamente con el ingrediente,
            # no a través de la receta.
            # sql = """
            # SELECT DISTINCT i.*
            # FROM ingrediente i
            # INNER JOIN receta_ingrediente ri
            #     ON i.id = ri.ingrediente_id
            # INNER JOIN receta r
            #     ON ri.receta_id = r.id
            # WHERE r.categoria_id = :id
            # ORDER BY i.nombre
            # """

            sql = """
            SELECT *
            FROM ingrediente
            WHERE categoria_id = :id
            ORDER BY nombre
            """

            ingredientes = db.session.execute(
                db.text(sql),
                {"id": seleccionado}
            ).fetchall()
        else:
            # Traer todos los ingredientes si no hay selección
            sql = "SELECT * FROM ingrediente ORDER BY nombre"
            ingredientes = db.session.execute(db.text(sql)).fetchall()
            seleccionado = "" # Normalizamos a vacío para el template

        # 4. Enviar datos al template reportes.html
        return self.render_template(
            'reportes.html',
            categorias=categorias,
            ingredientes=ingredientes,
            seleccionado=seleccionado
        )

# Registrar la vista en el menú bajo la categoría "Reportes"
appbuilder.add_view(
    ConsultaIngredientes,
    "Consulta de Ingredientes",
    icon="fa-list",
    category="Reportes"
)