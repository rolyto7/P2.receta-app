from flask import Flask
from .extensions import appbuilder, db

def setup_roles_and_users(appbuilder):
    sm = appbuilder.sm
    
    # 1. Create or get roles
    role_admin = sm.find_role("Admin")
    # Admin is built-in and has all permissions by default.
    
    role_supervisor = sm.find_role("Supervisor")
    if not role_supervisor:
        role_supervisor = sm.add_role("Supervisor")
        
    role_usuario = sm.find_role("Usuario")
    if not role_usuario:
        role_usuario = sm.add_role("Usuario")

    # 2. Grant permissions to Supervisor and Usuario roles
    supervisor_views = [
        "ProductoView", "ProveedorView", "PedidoView", "DetallePedidoView", 
        "ReportesView", "GraficasView", "TiendaPublicaView"
    ]
    usuario_views = [
        "ProductoView", "PedidoView", "DetallePedidoView", 
        "ReportesView", "GraficasView", "TiendaPublicaView"
    ]
    
    # Clear existing permissions to avoid duplicate entries
    role_supervisor.permissions = []
    role_usuario.permissions = []
    
    # Refresh permissions
    pvs = db.session.query(sm.permissionview_model).all()
    
    for pv in pvs:
        view_name = pv.view_menu.name
        perm_name = pv.permission.name
        
        # Supervisor permissions (all CRUD but NO delete)
        if view_name in supervisor_views:
            if perm_name not in ["can_delete", "muldelete"]:
                sm.add_permission_role(role_supervisor, pv)
                
        # Usuario permissions (read-only)
        if view_name in usuario_views:
            if perm_name in ["can_list", "can_show", "can_search", "show", "list", "search"]:
                sm.add_permission_role(role_usuario, pv)
                
    # Grant menu access permissions
    supervisor_menus = [
        "Catálogo", "Productos", "Compras", "Proveedores", "Ventas", "Pedidos", "Reportes", "Panel de Estadísticas",
        "Productos por Categoría", "Ventas por Cliente", "Pedidos por Estado",
        "Gráfica: Stock por Categoría", "Gráfica: Ventas por Cliente", "Gráfica: Productos más Vendidos",
        "Tienda Pública"
    ]
    usuario_menus = [
        "Catálogo", "Productos", "Ventas", "Pedidos", "Reportes", "Panel de Estadísticas",
        "Productos por Categoría", "Ventas por Cliente", "Pedidos por Estado",
        "Gráfica: Stock por Categoría", "Gráfica: Ventas por Cliente", "Gráfica: Productos más Vendidos",
        "Tienda Pública"
    ]
    
    for pv in pvs:
        view_name = pv.view_menu.name
        perm_name = pv.permission.name
        if perm_name == "menu_access":
            if view_name in supervisor_menus:
                sm.add_permission_role(role_supervisor, pv)
            if view_name in usuario_menus:
                sm.add_permission_role(role_usuario, pv)
                
    # Configure Public role for unauthenticated storefront access
    role_public = sm.find_role("Public")
    if not role_public:
        role_public = sm.add_role("Public")
    
    # Grant can_list permission on TiendaPublicaView to Public role
    pv_public = sm.find_permission_view_menu("can_list", "TiendaPublicaView")
    if pv_public:
        sm.add_permission_role(role_public, pv_public)
        
    # Grant menu access so they can see it in navbar
    pv_menu = sm.find_permission_view_menu("menu_access", "Tienda Pública")
    if pv_menu:
        sm.add_permission_role(role_public, pv_menu)

    # 3. Create Users with password 'admin123'
    # Admin User
    user_admin = sm.find_user(username="Admin")
    if not user_admin:
        sm.add_user(
            username="Admin",
            first_name="Administrador",
            last_name="Shopping-PC",
            email="admin@shoppingpc.com",
            role=sm.find_role("Admin"),
            password="admin123"
        )
        
    # Supervisor User
    user_super = sm.find_user(username="Supervisor")
    if not user_super:
        sm.add_user(
            username="Supervisor",
            first_name="Supervisor",
            last_name="Shopping-PC",
            email="super@shoppingpc.com",
            role=role_supervisor,
            password="admin123"
        )
        
    # Usuario User
    user_user = sm.find_user(username="Usuario")
    if not user_user:
        sm.add_user(
            username="Usuario",
            first_name="Usuario",
            last_name="Shopping-PC",
            email="user@shoppingpc.com",
            role=role_usuario,
            password="admin123"
        )


def seed_sample_data(db):
    from app.models.categoria import Categoria
    from app.models.proveedor import Proveedor
    from app.models.producto import Producto
    from app.models.cliente import Cliente
    from app.models.pedido import Pedido
    from app.models.detalle_pedido import DetallePedido
    from datetime import datetime

    if db.session.query(Categoria).count() == 0:
        # 1. Seed Categories
        cat_laptops = Categoria(nombre="Laptops", descripcion="Computadoras portátiles para trabajo y gaming")
        cat_cpus = Categoria(nombre="Procesadores", descripcion="CPUs de última generación para PC de escritorio")
        cat_gpus = Categoria(nombre="Tarjetas de Video", descripcion="GPUs de alto rendimiento NVIDIA y AMD")
        cat_perif = Categoria(nombre="Periféricos", descripcion="Teclados, ratones y accesorios gaming")
        
        db.session.add_all([cat_laptops, cat_cpus, cat_gpus, cat_perif])
        db.session.commit()

        # 2. Seed Suppliers
        prov_asus = Proveedor(nombre="ASUS", contacto="Juan ASUS", telefono="77788811", email="ventas@asus.com")
        prov_intel = Proveedor(nombre="Intel", contacto="Carlos Intel", telefono="77788822", email="ventas@intel.com")
        prov_nvidia = Proveedor(nombre="NVIDIA", contacto="Pedro NVIDIA", telefono="77788833", email="ventas@nvidia.com")
        prov_corsair = Proveedor(nombre="Corsair", contacto="Luisa Corsair", telefono="77788844", email="ventas@corsair.com")

        db.session.add_all([prov_asus, prov_intel, prov_nvidia, prov_corsair])
        db.session.commit()

        # 3. Seed Products
        p1 = Producto(nombre="Asus ROG Zephyrus G14", descripcion="Laptop Gamer AMD Ryzen 9, RTX 4070, 16GB RAM, 1TB SSD", precio=1850.00, stock=15, categoria=cat_laptops, proveedor=prov_asus)
        p2 = Producto(nombre="Intel Core i9-14900K", descripcion="Procesador 24 núcleos hasta 6.0 GHz LGA1700", precio=580.00, stock=20, categoria=cat_cpus, proveedor=prov_intel)
        p3 = Producto(nombre="NVIDIA GeForce RTX 4090", descripcion="Tarjeta Gráfica ASUS ROG Strix 24GB GDDR6X", precio=2200.00, stock=8, categoria=cat_gpus, proveedor=prov_nvidia)
        p4 = Producto(nombre="Teclado Mecánico Corsair K95", descripcion="Teclado mecánico Cherry MX Speed con retroiluminación RGB", precio=180.00, stock=30, categoria=cat_perif, proveedor=prov_corsair)
        p5 = Producto(nombre="Asus TUF Gaming A15", descripcion="Laptop Gamer AMD Ryzen 7, RTX 4060, 16GB RAM, 512GB SSD", precio=1050.00, stock=25, categoria=cat_laptops, proveedor=prov_asus)
        p6 = Producto(nombre="Intel Core i5-14600K", descripcion="Procesador 14 núcleos hasta 5.3 GHz LGA1700", precio=320.00, stock=40, categoria=cat_cpus, proveedor=prov_intel)

        db.session.add_all([p1, p2, p3, p4, p5, p6])
        db.session.commit()

        # 4. Seed Clients
        c1 = Cliente(nombre="Roly Lázaro", email="roly@gmail.com", telefono="65123456", direccion="Av. Arce #123")
        c2 = Cliente(nombre="Ana Maria", email="ana@gmail.com", telefono="65123457", direccion="Calle Murillo #456")
        c3 = Cliente(nombre="Carlos Gomez", email="carlos@gmail.com", telefono="65123458", direccion="Zona Sur C. 15")

        db.session.add_all([c1, c2, c3])
        db.session.commit()

        # 5. Seed Orders
        ped1 = Pedido(cliente=c1, fecha=datetime(2026, 6, 20, 14, 30), estado="Entregado", total=2030.00)
        db.session.add(ped1)
        db.session.commit()
        det1_1 = DetallePedido(pedido=ped1, producto=p1, cantidad=1, precio_unitario=1850.00)
        det1_2 = DetallePedido(pedido=ped1, producto=p4, cantidad=1, precio_unitario=180.00)
        db.session.add_all([det1_1, det1_2])

        ped2 = Pedido(cliente=c2, fecha=datetime(2026, 6, 22, 10, 15), estado="Enviado", total=2780.00)
        db.session.add(ped2)
        db.session.commit()
        det2_1 = DetallePedido(pedido=ped2, producto=p3, cantidad=1, precio_unitario=2200.00)
        det2_2 = DetallePedido(pedido=ped2, producto=p2, cantidad=1, precio_unitario=580.00)
        db.session.add_all([det2_1, det2_2])

        ped3 = Pedido(cliente=c3, fecha=datetime(2026, 6, 23, 18, 0), estado="Pendiente", total=1370.00)
        db.session.add(ped3)
        db.session.commit()
        det3_1 = DetallePedido(pedido=ped3, producto=p5, cantidad=1, precio_unitario=1050.00)
        det3_2 = DetallePedido(pedido=ped3, producto=p6, cantidad=1, precio_unitario=320.00)
        db.session.add_all([det3_1, det3_2])

        db.session.commit()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object("config")
    db.init_app(app)
    
    with app.app_context():
        appbuilder.init_app(app, db.session)
        
        # Load models
        from app.models.categoria import Categoria
        from app.models.proveedor import Proveedor
        from app.models.producto import Producto
        from app.models.cliente import Cliente
        from app.models.pedido import Pedido
        from app.models.detalle_pedido import DetallePedido

        # Create all tables in database
        db.create_all()

        # Load views
        from app.views.categoria_view import CategoriaView
        from app.views.proveedor_view import ProveedorView
        from app.views.producto_view import ProductoView
        from app.views.cliente_view import ClienteView
        from app.views.pedido_view import PedidoView
        from app.views.reportes import ReportesView, GraficasView
        from app.views.tienda_view import TiendaPublicaView

        # Register public storefront view
        appbuilder.add_view(TiendaPublicaView, "Tienda Pública", icon="fa-shopping-bag")

        # Register standard views in menu
        appbuilder.add_view(ProductoView, "Productos", icon="fa-laptop", category="Catálogo")
        appbuilder.add_view(CategoriaView, "Categorías", icon="fa-folder", category="Configuración")
        appbuilder.add_view(ProveedorView, "Proveedores", icon="fa-truck", category="Compras")
        appbuilder.add_view(ClienteView, "Clientes", icon="fa-users", category="Clientes")
        appbuilder.add_view(PedidoView, "Pedidos", icon="fa-shopping-cart", category="Ventas")

        # Register custom report views and sub-links
        appbuilder.add_view_no_menu(ReportesView)
        appbuilder.add_link("Productos por Categoría", href="/reportes/productos", category="Reportes", icon="fa-file-text-o")
        appbuilder.add_link("Ventas por Cliente", href="/reportes/ventas", category="Reportes", icon="fa-user-circle-o")
        appbuilder.add_link("Pedidos por Estado", href="/reportes/pedidos", category="Reportes", icon="fa-check-square-o")

        # Register custom charts view under Reportes
        appbuilder.add_view(GraficasView, "Panel de Estadísticas", icon="fa-bar-chart", category="Reportes")
        appbuilder.add_link("Gráfica: Stock por Categoría", href="/graficas/?chart=stock", category="Reportes", icon="fa-laptop")
        appbuilder.add_link("Gráfica: Ventas por Cliente", href="/graficas/?chart=sales", category="Reportes", icon="fa-money")
        appbuilder.add_link("Gráfica: Productos más Vendidos", href="/graficas/?chart=products", category="Reportes", icon="fa-fire")

        # Seed roles, permissions, users
        setup_roles_and_users(appbuilder)

        # Seed sample store data
        seed_sample_data(db)

    return app
