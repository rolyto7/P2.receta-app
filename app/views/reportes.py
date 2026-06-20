from flask import request
from app.extensions import db
from flask_appbuilder import BaseView, expose
from app.models.categoria import Categoria


class ReporteSimpleView(BaseView):

    @expose("/", methods=["GET", "POST"])
    def list(self):
        # 1. Traer todas las categorías para el select
        categorias = db.session.query(Categoria).all()

        # 2. Capturar la categoría seleccionada
        # (antes se llamaba "categoria_seleccionada" pero el template
        #  espera la variable "seleccionado", por eso no llegaba el dato)
        seleccionado = request.form.get('cat_id')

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
            seleccionado = ""  # Normalizamos a vacío para el template

        # 4. Enviar datos al template reportes.html
        return self.render_template(
            "reportes.html",
            categorias=categorias,
            ingredientes=ingredientes,
            seleccionado=seleccionado
        )