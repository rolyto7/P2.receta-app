from flask import request, jsonify
from flask_appbuilder import BaseView, expose
from app.extensions import db
from app.models.producto import Producto
from app.models.categoria import Categoria
from app.models.cliente import Cliente
from app.models.pedido import Pedido
from app.models.detalle_pedido import DetallePedido
from datetime import datetime
from flask_wtf.csrf import generate_csrf

class TiendaPublicaView(BaseView):
    route_base = "/tienda"

    @expose("/")
    @expose("/categoria/<int:cat_id>")
    def list(self, cat_id=None):
        categorias = db.session.query(Categoria).all()
        productos_todos = db.session.query(Producto).all()
        if cat_id:
            productos = db.session.query(Producto).filter_by(categoria_id=cat_id).all()
            cat_sel = db.session.query(Categoria).get(cat_id)
            nombre_cat = cat_sel.nombre if cat_sel else "Todos"
        else:
            productos = productos_todos
            nombre_cat = "Todos"
            
        return self.render_template(
            "tienda_publica.html",
            categorias=categorias,
            productos=productos,
            productos_todos=productos_todos,
            nombre_cat=nombre_cat,
            cat_id=cat_id,
            csrf_token=generate_csrf()
        )

    @expose("/checkout", methods=["POST"])
    def checkout(self):
        data = request.json
        if not data:
            return jsonify({"success": False, "message": "Datos de compra no válidos."}), 400
            
        nombre = data.get("nombre")
        email = data.get("email")
        direccion = data.get("direccion")
        items = data.get("items", [])
        discount_pct = float(data.get("discount_pct", 0))
        coupon = data.get("coupon", "")
        
        if not nombre or not email or not direccion or not items:
            return jsonify({"success": False, "message": "Por favor, complete todos los campos obligatorios."}), 400
            
        try:
            # 1. Get or Create Client
            cliente = db.session.query(Cliente).filter_by(email=email).first()
            if not cliente:
                cliente = Cliente(nombre=nombre, email=email, direccion=direccion, telefono="00000000")
                db.session.add(cliente)
                db.session.flush() # Populate ID
            
            # 2. Calculate Total & Validate Stock
            total = 0.0
            detalle_items = []
            
            for item in items:
                prod_id = int(item.get("id"))
                qty = int(item.get("quantity", 0))
                
                # Fetch product
                producto = db.session.query(Producto).get(prod_id)
                if not producto:
                    return jsonify({"success": False, "message": f"Producto no encontrado (ID: {prod_id})."}), 404
                    
                if producto.stock < qty:
                    return jsonify({"success": False, "message": f"Stock insuficiente para '{producto.nombre}'. Disponible: {producto.stock} unidades."}), 400
                    
                # Deduct stock
                producto.stock -= qty
                
                item_total = producto.precio * qty
                total += item_total
                detalle_items.append((producto, qty, producto.precio))
                
            # Apply coupon discount
            descuento = total * discount_pct
            total_final = total - descuento
            
            # 3. Create Order
            pedido = Pedido(
                cliente=cliente,
                fecha=datetime.now(),
                estado="Pendiente",
                total=total_final
            )
            db.session.add(pedido)
            db.session.flush() # Populate ID
            
            # 4. Create Order Details
            for prod, qty, price in detalle_items:
                detalle = DetallePedido(
                    pedido=pedido,
                    producto=prod,
                    cantidad=qty,
                    precio_unitario=price
                )
                db.session.add(detalle)
                
            db.session.commit()
            
            return jsonify({
                "success": True,
                "invoice_num": f"INV-BO-{pedido.id:06d}",
                "cliente": cliente.nombre,
                "email": cliente.email,
                "direccion": cliente.direccion,
                "fecha": pedido.fecha.strftime("%Y-%m-%d %H:%M"),
                "descuento": descuento,
                "total": total_final,
                "pedido_id": pedido.id
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"success": False, "message": f"Error al registrar compra: {str(e)}"}), 500

