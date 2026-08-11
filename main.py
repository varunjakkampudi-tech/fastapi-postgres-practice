from fastapi import Depends, FastAPI
from models import Products
from database import session, engine
from database_models import Products as DatabaseProduct, Base
from sqlalchemy.orm import Session

app = FastAPI()
products = [
    Products(id=1, title="Laptop", price=10000, quantity=5),
    Products(id=2, title="Monitor", price=2000, quantity=3),
    Products(id=3, title="Mobile", price=5000, quantity=10),
]

def initDB():
    Base.metadata.create_all(bind=engine)
    db = session()

    count = db.query(DatabaseProduct).count()

    if (count == 0):
        for product in products:
            db.add(DatabaseProduct(
                id=product.id,
                title=product.title,
                price=product.price,
                quantity=product.quantity,
            ))

    
    db.commit()
    db.close()

initDB()

def getDB():
    db = session()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def server():
    return "Web server is running"

@app.get("/products")
def getProducts():
    return products

@app.get("/dbproducts")
def getDBProducts(db: Session = Depends(getDB)):
    dbProducts = db.query(DatabaseProduct).all()
    return dbProducts

@app.get("/product/{id}")
def getProductDetails(id: int):
    for product in products:
        if product.id == id:
            return products[id - 1]

    return "Product not found"

@app.get("/dbproduct/{id}")
def getDBProductDetails(id: int, db: Session = Depends(getDB)):
    dbProducts = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).first()
    if dbProducts:
        return dbProducts
    
    return "Product not found"

@app.post("/product")
def addProduct(product: Products):
    products.append(product)
    return product

@app.post("/dbproduct")
def addDBProduct(product: Products, db: Session = Depends(getDB)):
    db.add(DatabaseProduct(
        id=product.id,
        title=product.title,
        price=product.price,
        quantity=product.quantity,
    ))
    db.commit()
    return getDBProducts(db)

@app.put("/product")
def updateProduct(id: int, product: Products):
    for i in range(0, len(products)):
        if (products[i].id == id):
            products[i] = product
            return product

    return "Product Not Found"

@app.put("/dbproduct")
def updateDBProduct(id: int, product: Products, db: Session = Depends(getDB)):
    updated = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).update({
        "title": product.title,
        "price": product.price,
        "quantity": product.quantity,
    })
    db.commit()
    if updated:
        return "Updated successfully"

    return "Product Not Found"

@app.delete("/product")
def deleteProduct(id: int):
    for i in range(0, len(products)):
        if (products[i].id == id):
            del products[i]
            return "Deleted successfully"

    return "Product Not Found"


@app.delete("/dbproduct")
def deleteDBProduct(id: int, db : Session = Depends(getDB)):
    deleted = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).delete()
    db.commit()
    
    if deleted:
        return "Deleted successfully"

    return "Product Not Found"
