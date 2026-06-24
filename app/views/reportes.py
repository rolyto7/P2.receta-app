from flask import request
from app.extensions import db
from flask_appbuilder import BaseView, expose
from app.models.categoria import Categoria
from app.models.cliente import Cliente
from app.models.pedido import Pedido

class ReportesView(BaseView):
    route_base = "/reportes"

    @expose("/productos", methods=["GET", "POST"])
    def productos_por_categoria(self):
        categorias = db.session.query(Categoria).all()
        seleccionado = request.form.get("cat_id")
        
        if seleccionado and seleccionado != "" and seleccionado != "None":
            sql = """
            SELECT p.id, p.nombre, p.precio, p.stock, prov.nombre AS proveedor_nombre
            FROM producto p
            JOIN proveedor prov ON p.proveedor_id = prov.id
            WHERE p.categoria_id = :cat_id
            ORDER BY p.nombre
            """
            productos = db.session.execute(
                db.text(sql),
                {"cat_id": seleccionado}
            ).fetchall()
        else:
            sql = """
            SELECT p.id, p.nombre, p.precio, p.stock, prov.nombre AS proveedor_nombre
            FROM producto p
            JOIN proveedor prov ON p.proveedor_id = prov.id
            ORDER BY p.nombre
            """
            productos = db.session.execute(db.text(sql)).fetchall()
            seleccionado = ""

        return self.render_template(
            "reporte_productos.html",
            categorias=categorias,
            productos=productos,
            seleccionado=seleccionado
        )

    @expose("/ventas", methods=["GET", "POST"])
    def ventas_por_cliente(self):
        clientes = db.session.query(Cliente).all()
        seleccionado = request.form.get("cliente_id")

        if seleccionado and seleccionado != "" and seleccionado != "None":
            sql = """
            SELECT ped.id, ped.fecha, ped.estado, ped.total
            FROM pedido ped
            WHERE ped.cliente_id = :cliente_id
            ORDER BY ped.fecha DESC
            """
            pedidos = db.session.execute(
                db.text(sql),
                {"cliente_id": seleccionado}
            ).fetchall()
        else:
            sql = """
            SELECT ped.id, ped.fecha, ped.estado, ped.total, c.nombre AS cliente_nombre
            FROM pedido ped
            JOIN cliente c ON ped.cliente_id = c.id
            ORDER BY ped.fecha DESC
            """
            pedidos = db.session.execute(db.text(sql)).fetchall()
            seleccionado = ""

        return self.render_template(
            "reporte_ventas.html",
            clientes=clientes,
            pedidos=pedidos,
            seleccionado=seleccionado
        )

    @expose("/pedidos", methods=["GET", "POST"])
    def pedidos_por_estado(self):
        estados = ["Pendiente", "Enviado", "Entregado"]
        seleccionado = request.form.get("estado")

        if seleccionado and seleccionado in estados:
            sql = """
            SELECT ped.id, c.nombre AS cliente_nombre, ped.fecha, ped.total
            FROM pedido ped
            JOIN cliente c ON ped.cliente_id = c.id
            WHERE ped.estado = :estado
            ORDER BY ped.fecha DESC
            """
            pedidos = db.session.execute(
                db.text(sql),
                {"estado": seleccionado}
            ).fetchall()
        else:
            sql = """
            SELECT ped.id, c.nombre AS cliente_nombre, ped.fecha, ped.estado, ped.total
            FROM pedido ped
            JOIN cliente c ON ped.cliente_id = c.id
            ORDER BY ped.fecha DESC
            """
            pedidos = db.session.execute(db.text(sql)).fetchall()
            seleccionado = ""

        return self.render_template(
            "reporte_pedidos.html",
            estados=estados,
            pedidos=pedidos,
            seleccionado=seleccionado
        )


class GraficasView(BaseView):
    route_base = "/graficas"

    @expose("/")
    def show_charts(self):
        # Fetch data for Chart 1: Stock by Category
        sql_stock = """
        SELECT c.nombre, SUM(p.stock) AS total_stock
        FROM producto p
        JOIN categoria c ON p.categoria_id = c.id
        GROUP BY c.nombre
        """
        stock_data = db.session.execute(db.text(sql_stock)).fetchall()
        stock_labels = [row[0] for row in stock_data]
        stock_values = [int(row[1]) for row in stock_data]

        # Fetch data for Chart 2: Total Sales by Client
        sql_sales = """
        SELECT c.nombre, SUM(ped.total) AS total_spent
        FROM pedido ped
        JOIN cliente c ON ped.cliente_id = c.id
        GROUP BY c.nombre
        """
        sales_data = db.session.execute(db.text(sql_sales)).fetchall()
        sales_labels = [row[0] for row in sales_data]
        sales_values = [float(row[1]) for row in sales_data]

        # Fetch data for Chart 3: Top Products Sold (quantities)
        sql_products = """
        SELECT p.nombre, SUM(dp.cantidad) AS total_sold
        FROM detalle_pedido dp
        JOIN producto p ON dp.producto_id = p.id
        GROUP BY p.nombre
        ORDER BY total_sold DESC
        LIMIT 5
        """
        products_data = db.session.execute(db.text(sql_products)).fetchall()
        products_labels = [row[0] for row in products_data]
        products_values = [int(row[1]) for row in products_data]

        return self.render_template(
            "graficas.html",
            stock_labels=stock_labels,
            stock_values=stock_values,
            sales_labels=sales_labels,
            sales_values=sales_values,
            products_labels=products_labels,
            products_values=products_values
        )