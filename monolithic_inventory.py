from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# --- 1. Database setup ---
DB_URL = "postgresql://inventory:inventory@localhost:5432/inventory"
engine = create_engine(DB_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

# --- 2. Define Product table ---
class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

    def __repr__(self):
        return f"Product(id={self.id}, name='{self.name}', quantity={self.quantity}, price={self.price})"

# Create table
Base.metadata.create_all(engine)

# --- 3. CRUD Operations ---
def add_product():
    name = input("Enter product name: ")
    quantity = int(input("Enter quantity (≥0): "))
    price = float(input("Enter price per unit (≥0): "))
    if quantity < 0 or price < 0:
        print("Error: Quantity and price must be non-negative.")
        return
    product = Product(name=name, quantity=quantity, price=price)
    session.add(product)
    session.commit()
    print("Product added successfully!")

def view_products():
    products = session.query(Product).all()
    if not products:
        print("No products found.")
        return
    for p in products:
        print(p)

def update_product():
    product_id = int(input("Enter product ID to update: "))
    product = session.query(Product).get(product_id)
    if not product:
        print("Product not found.")
        return
    name = input(f"Enter new name ({product.name}): ") or product.name
    quantity_input = input(f"Enter new quantity ({product.quantity}): ")
    price_input = input(f"Enter new price ({product.price}): ")
    
    quantity = int(quantity_input) if quantity_input else product.quantity
    price = float(price_input) if price_input else product.price
    
    if quantity < 0 or price < 0:
        print("Error: Quantity and price must be non-negative.")
        return
    
    product.name = name
    product.quantity = quantity
    product.price = price
    session.commit()
    print("Product updated successfully!")

def delete_product():
    product_id = int(input("Enter product ID to delete: "))
    product = session.query(Product).get(product_id)
    if not product:
        print("Product not found.")
        return
    session.delete(product)
    session.commit()
    print("Product deleted successfully!")

# --- 4. Main loop ---
def main():
    while True:
        print("\n--- Product Inventory ---")
        print("1. Add Product")
        print("2. View Products")
        print("3. Update Product")
        print("4. Delete Product")
        print("5. Exit")
        choice = input("Choose an option: ")
        
        if choice == "1":
            add_product()
        elif choice == "2":
            view_products()
        elif choice == "3":
            update_product()
        elif choice == "4":
            delete_product()
        elif choice == "5":
            break
        else:
            print("Invalid choice, try again.")

if __name__ == "__main__":
    main()
