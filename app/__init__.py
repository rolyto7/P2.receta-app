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

    # If the new products matching the screenshots are not loaded, reset and load them
    if db.session.query(Producto).filter(Producto.nombre.like("%Helios%")).count() == 0:
        # Clear existing tables (order of deletion respects foreign key constraints)
        db.session.query(DetallePedido).delete()
        db.session.query(Pedido).delete()
        db.session.query(Cliente).delete()
        db.session.query(Producto).delete()
        db.session.query(Proveedor).delete()
        db.session.query(Categoria).delete()
        db.session.commit()

        # 1. Seed Categories
        cat_gabinetes = Categoria(nombre="Gabinetes", descripcion="Chasis y gabinetes para PC de escritorio")
        cat_cpus = Categoria(nombre="Procesadores", descripcion="Procesadores Intel y AMD para PC")
        cat_ram = Categoria(nombre="Memorias RAM", descripcion="Memorias RAM DDR4 y DDR5 para PC y portátiles")
        cat_fuentes = Categoria(nombre="Fuentes de Poder", descripcion="Fuentes de alimentación con certificación de eficiencia")
        cat_gpus = Categoria(nombre="Tarjetas de Video", descripcion="Tarjetas de video NVIDIA GeForce y AMD Radeon")
        cat_ssd = Categoria(nombre="SSD", descripcion="Unidades de estado sólido NVMe y SATA de alta velocidad")
        cat_laptops = Categoria(nombre="Laptops", descripcion="Computadoras portátiles gaming, profesionales y de oficina")
        
        db.session.add_all([cat_gabinetes, cat_cpus, cat_ram, cat_fuentes, cat_gpus, cat_ssd, cat_laptops])
        db.session.commit()

        # 2. Seed Suppliers
        prov_asus = Proveedor(nombre="ASUS", contacto="Juan ASUS", telefono="77788811", email="ventas@asus.com")
        prov_intel = Proveedor(nombre="Intel", contacto="Carlos Intel", telefono="77788822", email="ventas@intel.com")
        prov_amd = Proveedor(nombre="AMD", contacto="Mario AMD", telefono="77788815", email="ventas@amd.com")
        prov_acer = Proveedor(nombre="Acer", contacto="Sandro Acer", telefono="77788816", email="ventas@acer.com")
        prov_corsair = Proveedor(nombre="Corsair", contacto="Luisa Corsair", telefono="77788844", email="ventas@corsair.com")
        prov_xzeal = Proveedor(nombre="Xzeal", contacto="Rudy Xzeal", telefono="77788817", email="ventas@xzeal.com")
        prov_xfx = Proveedor(nombre="XFX", contacto="Félix XFX", telefono="77788818", email="ventas@xfx.com")
        prov_kingston = Proveedor(nombre="Kingston", contacto="Kevin Kingston", telefono="77788819", email="ventas@kingston.com")
        prov_sapphire = Proveedor(nombre="Sapphire", contacto="Saúl Sapphire", telefono="77788820", email="ventas@sapphire.com")
        prov_adata = Proveedor(nombre="Adata", contacto="Alan Adata", telefono="77788821", email="ventas@adata.com")
        prov_sandisk = Proveedor(nombre="SanDisk", contacto="Samuel SanDisk", telefono="77788823", email="ventas@sandisk.com")
        prov_lenovo = Proveedor(nombre="Lenovo", contacto="Laura Lenovo", telefono="77788824", email="ventas@lenovo.com")
        prov_dell = Proveedor(nombre="Dell", contacto="Diego Dell", telefono="77788825", email="ventas@dell.com")

        db.session.add_all([
            prov_asus, prov_intel, prov_amd, prov_acer, prov_corsair, prov_xzeal, 
            prov_xfx, prov_kingston, prov_sapphire, prov_adata, prov_sandisk, prov_lenovo, prov_dell
        ])
        db.session.commit()

        # 3. Seed Products (Values match screenshots in Bs.)
        # Gabinetes
        p1 = Producto(nombre="Gabinete ASUS ROG Strix Helios White Edition, Midi-Tower, ATX/EATX/Micro-ATX", descripcion="Gabinete gamer premium con paneles de vidrio templado, marco de aluminio y soporte para radiadores de hasta 420mm.", precio=4149.00, stock=15, categoria=cat_gabinetes, proveedor=prov_asus)
        p2 = Producto(nombre="Gabinete Xzeal XZ105 RGB Metal", descripcion="Chasis con iluminación RGB, panel lateral acrílico y excelente flujo de aire.", precio=550.00, stock=10, categoria=cat_gabinetes, proveedor=prov_xzeal)
        
        # Procesadores
        p3 = Producto(nombre="Procesador Intel Core i7-14700F, LGA 1700, 5.40GHz, 20 Núcleos, 33MB Caché", descripcion="Procesador de 14a generación Intel Core i7 para socket LGA1700, ideal para gaming y multitarea pesada.", precio=6459.00, stock=8, categoria=cat_cpus, proveedor=prov_intel)
        p4 = Producto(nombre="Procesador AMD Ryzen 7 9850X3D con AMD Radeon Graphics, AM5", descripcion="Procesador premium Ryzen 7 con tecnología 3D V-Cache para el máximo rendimiento en juegos.", precio=13069.00, stock=9, categoria=cat_cpus, proveedor=prov_amd)
        p5 = Producto(nombre="Procesador AMD Ryzen 7 9800X3D, 8 Núcleos, 4.2GHz, AM5", descripcion="Excelente procesador para gaming con Socket AM5 de última generación.", precio=9149.00, stock=12, categoria=cat_cpus, proveedor=prov_amd)
        p6 = Producto(nombre="Procesador Intel Core Ultra 5 225 con Intel Graphics, LGA1851", descripcion="Nueva generación de procesadores Intel Ultra 5 con bajo consumo de energía y alto rendimiento.", precio=3629.00, stock=11, categoria=cat_cpus, proveedor=prov_intel)
        p7 = Producto(nombre="Procesador AMD Ryzen 7 5700X, Socket AM4, 3.4GHz, 8 Núcleos", descripcion="El clásico procesador gaming AM4 de alto rendimiento y precio accesible.", precio=3409.00, stock=20, categoria=cat_cpus, proveedor=prov_amd)
        
        # Memorias RAM
        p8 = Producto(nombre="Kit Memoria RAM Acer VESTA II DDR5, 6000MHz, 32GB - 2 x 16GB, CL32, XMP/EXPO, Plata", descripcion="Memoria RAM DDR5 de alto rendimiento con difusor de calor plateado e iluminación RGB integrada.", precio=8639.00, stock=27, categoria=cat_ram, proveedor=prov_acer)
        p9 = Producto(nombre="Memoria RAM Corsair Vengeance RGB DDR5 32GB 5600MHz", descripcion="Módulo de memoria DDR5 Corsair optimizado para placas madre Intel y AMD.", precio=1550.00, stock=18, categoria=cat_ram, proveedor=prov_corsair)
        
        # Fuentes de Poder
        p10 = Producto(nombre="Fuente de Poder Xzeal XZPS650M1B 80 PLUS Bronze ATX, Modular, 24-pin ATX, 120mm", descripcion="Fuente de alimentación modular de 650W con certificación 80 PLUS Bronze y ventilador silencioso.", precio=779.00, stock=7, categoria=cat_fuentes, proveedor=prov_xzeal)
        p11 = Producto(nombre="Fuente de Poder Corsair RM850x 850W 80 PLUS Gold", descripcion="Fuente 100% modular de 850W con certificación Gold y componentes de alta calidad.", precio=1650.00, stock=12, categoria=cat_fuentes, proveedor=prov_corsair)
        
        # Tarjetas de Video
        p12 = Producto(nombre="Tarjeta de Video ASUS AMD Radeon RX 9070 XT 16GB GDDR6", descripcion="Tarjeta gráfica premium de gama alta con excelente sistema de refrigeración ASUS triple fan.", precio=12459.00, stock=15, categoria=cat_gpus, proveedor=prov_asus)
        p13 = Producto(nombre="Tarjeta de Video XFX AMD Radeon RX 9060 XT 12GB GDDR6", descripcion="Excelente GPU de gama media para jugar todo en resolución 1440p con altos FPS.", precio=7879.00, stock=22, categoria=cat_gpus, proveedor=prov_xfx)
        p14 = Producto(nombre="Tarjeta de Video Sapphire AMD Radeon RX 7800 XT 16GB", descripcion="Tarjeta gráfica premium Sapphire Pulse ideal para gaming a 1440p y 4K.", precio=7419.00, stock=14, categoria=cat_gpus, proveedor=prov_sapphire)
        p15 = Producto(nombre="Tarjeta de Video XFX AMD Radeon RX 9060 12GB GDDR6", descripcion="Tarjeta de video XFX Speedster con refrigeración eficiente y diseño sobrio.", precio=7319.00, stock=9, categoria=cat_gpus, proveedor=prov_xfx)
        
        # SSD
        p16 = Producto(nombre="SSD Kingston SNV3S NVMe, 1TB, M.2, 4000MB/s PCIe 4.0", descripcion="Unidad de estado sólido NVMe M.2 de alta velocidad y excelente relación calidad-precio.", precio=2649.00, stock=35, categoria=cat_ssd, proveedor=prov_kingston)
        p17 = Producto(nombre="SSD Acer Predator GM7 NVMe, 1TB, M.2, 6500MB/s PCIe 4.0", descripcion="SSD M.2 PCIe 4.0 premium con velocidades de lectura ultrarrápidas de hasta 6500 MB/s.", precio=2769.00, stock=18, categoria=cat_ssd, proveedor=prov_acer)
        p18 = Producto(nombre="SSD Adata Legend 900 NVMe, 1TB, M.2, 4700MB/s PCIe 4.0", descripcion="SSD Adata Legend con difusor térmico para mantener temperaturas óptimas en uso intenso.", precio=3119.00, stock=25, categoria=cat_ssd, proveedor=prov_adata)
        p19 = Producto(nombre="SSD SanDisk Optimus GX PRO NVMe, 1TB, M.2 PCIe 4.0", descripcion="Unidad de almacenamiento premium SanDisk para creadores de contenido y gamers.", precio=6649.00, stock=10, categoria=cat_ssd, proveedor=prov_sandisk)
        
        # Laptops
        p20 = Producto(nombre="Laptop Lenovo ThinkPad T14 Gen 6, 14\" 1920x1200 WUXGA, Intel Core Ultra 7", descripcion="Computadora portátil empresarial con chasis ultrarresistente, procesador Intel Core Ultra 7 y 32GB RAM.", precio=33199.00, stock=15, categoria=cat_laptops, proveedor=prov_lenovo)
        p21 = Producto(nombre="Laptop Lenovo ThinkBook 16 G8 IRL, 16\" 1920x1200 WUXGA, Intel Core 7", descripcion="Portátil elegante de aluminio, pantalla grande de 16 pulgadas y procesador Intel Core 7.", precio=23789.00, stock=8, categoria=cat_laptops, proveedor=prov_lenovo)
        p22 = Producto(nombre="Laptop Gamer Lenovo LOQ 15IAX9, 15.6\" 1920x1080 Full HD, Intel Core i5", descripcion="Laptop gamer de entrada con tarjeta gráfica dedicada NVIDIA RTX, ideal para estudiantes y jugadores.", precio=20199.00, stock=27, categoria=cat_laptops, proveedor=prov_lenovo)
        p23 = Producto(nombre="Laptop Gamer Dell Aurora 16, 16\" 2560x1600, Intel Core 7 240H", descripcion="Laptop gamer premium con pantalla QHD de 165Hz y procesador Intel de alto rendimiento.", precio=28889.00, stock=7, categoria=cat_laptops, proveedor=prov_dell)

        db.session.add_all([
            p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15, p16, p17, p18, p19, p20, p21, p22, p23
        ])
        db.session.commit()

        # 4. Seed Clients
        c1 = Cliente(nombre="Roly Lázaro", email="roly@gmail.com", telefono="65123456", direccion="Av. Arce #123")
        c2 = Cliente(nombre="Ana Maria", email="ana@gmail.com", telefono="65123457", direccion="Calle Murillo #456")
        c3 = Cliente(nombre="Carlos Gomez", email="carlos@gmail.com", telefono="65123458", direccion="Zona Sur C. 15")

        db.session.add_all([c1, c2, c3])
        db.session.commit()

        # 5. Seed Orders
        ped1 = Pedido(cliente=c1, fecha=datetime(2026, 6, 20, 14, 30), estado="Entregado", total=12839.00)
        db.session.add(ped1)
        db.session.commit()
        det1_1 = DetallePedido(pedido=ped1, producto=p1, cantidad=1, precio_unitario=4149.00)
        det1_2 = DetallePedido(pedido=ped1, producto=p8, cantidad=1, precio_unitario=8639.00)
        db.session.add_all([det1_1, det1_2])

        ped2 = Pedido(cliente=c2, fecha=datetime(2026, 6, 22, 10, 15), estado="Enviado", total=18918.00)
        db.session.add(ped2)
        db.session.commit()
        det2_1 = DetallePedido(pedido=ped2, producto=p12, cantidad=1, precio_unitario=12459.00)
        det2_2 = DetallePedido(pedido=ped2, producto=p3, cantidad=1, precio_unitario=6459.00)
        db.session.add_all([det2_1, det2_2])

        ped3 = Pedido(cliente=c3, fecha=datetime(2026, 6, 23, 18, 0), estado="Pendiente", total=23828.00)
        db.session.add(ped3)
        db.session.commit()
        det3_1 = DetallePedido(pedido=ped3, producto=p22, cantidad=1, precio_unitario=20199.00)
        det3_2 = DetallePedido(pedido=ped3, producto=p6, cantidad=1, precio_unitario=3629.00)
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
