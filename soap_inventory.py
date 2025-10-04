# soap_inventory.py

# --------------------------
# Import required libraries
# --------------------------
from spyne import Application, rpc, ServiceBase, Integer, Unicode, Float
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from sqlalchemy import create_engine, Column, Integer as SQLInt, String, Float as SQLFloat
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import IntegrityError

# --------------------------
# Database setup (SQLAlchemy)
# --------------------------
# Connect to PostgreSQL
DATABASE_URL = "postgresql://inventory:inventory@localhost:5432/inventory"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# --------------------------
# Product model definition
# --------------------------
class Product(Base):
    __tablename__ = "products"
    id = Column(SQLInt, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    quantity = Column(SQLInt, nullable=False)
    price = Column(SQLFloat, nullable=False)

# Create tables if not exist
Base.metadata.create_all(bind=engine)

# --------------------------
# SOAP Service definition
# --------------------------
class InventoryService(ServiceBase):
    """
    Spyne SOAP Service for managing Product inventory.
    Exposes CreateProduct, GetProduct, UpdateProduct, DeleteProduct endpoints.
    """

    @rpc(Unicode, Integer, Float, _returns=Unicode)
    def CreateProduct(ctx, name, quantity, price):
        """Create a new product in the database"""
        # Input validation
        if quantity < 0 or price < 0:
            return "Error: Quantity and price must be non-negative."
        
        session = SessionLocal()
        try:
            product = Product(name=name, quantity=quantity, price=price)
            session.add(product)
            session.commit()
            return f"Product '{name}' created with ID {product.id}."
        except IntegrityError:
            session.rollback()
            return "Error: Could not create product (possible duplicate ID)."
        finally:
            session.close()

    @rpc(Integer, _returns=Unicode)
    def GetProduct(ctx, product_id):
        """Retrieve a product by ID"""
        session = SessionLocal()
        product = session.query(Product).filter_by(id=product_id).first()
        session.close()
        if product:
            return f"ID: {product.id}, Name: {product.name}, Quantity: {product.quantity}, Price: {product.price}"
        return "Product not found."

    @rpc(Integer, Unicode, Integer, Float, _returns=Unicode)
    def UpdateProduct(ctx, product_id, name, quantity, price):
        """Update an existing product"""
        if quantity < 0 or price < 0:
            return "Error: Quantity and price must be non-negative."
        
        session = SessionLocal()
        product = session.query(Product).filter_by(id=product_id).first()
        if not product:
            session.close()
            return "Product not found."
        
        product.name = name
        product.quantity = quantity
        product.price = price
        session.commit()
        session.close()
        return f"Product ID {product_id} updated successfully."

    @rpc(Integer, _returns=Unicode)
    def DeleteProduct(ctx, product_id):
        """Delete a product by ID"""
        session = SessionLocal()
        product = session.query(Product).filter_by(id=product_id).first()
        if not product:
            session.close()
            return "Product not found."
        
        session.delete(product)
        session.commit()
        session.close()
        return f"Product ID {product_id} deleted successfully."

# --------------------------
# Spyne application setup
# --------------------------
application = Application(
    [InventoryService],
    tns="spyne.inventory.soap",
    in_protocol=Soap11(validator='lxml'),
    out_protocol=Soap11()
)

# WSGI application
wsgi_app = WsgiApplication(application)

# --------------------------
# Run the SOAP server
# --------------------------
if __name__ == "__main__":
    from wsgiref.simple_server import make_server
    print("Starting SOAP server on http://127.0.0.1:8000")
    server = make_server("127.0.0.1", 8000, wsgi_app)
    server.serve_forever()
