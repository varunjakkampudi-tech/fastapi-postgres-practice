from threading import Lock

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import Products
from database import session, engine
from database_models import Products as DatabaseProduct, Base
from psycopg2.errorcodes import UNIQUE_VIOLATION
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)
products = [
    Products(id=1, title="Laptop", price=10000, quantity=5),
    Products(id=2, title="Monitor", price=2000, quantity=3),
    Products(id=3, title="Mobile", price=5000, quantity=10),
]

products_lock = Lock()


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
    with products_lock:
        return products.copy()

@app.get("/dbproducts")
def getDBProducts(db: Session = Depends(getDB)):
    dbProducts = db.query(DatabaseProduct).all()
    return dbProducts

@app.get("/product/{id}")
def getProductDetails(id: int):
    with products_lock:
        for product in products:
            if product.id == id:
                return product
    raise HTTPException(status_code=404, detail="Product not found")

@app.get("/dbproduct/{id}")
def getDBProductDetails(id: int, db: Session = Depends(getDB)):
    dbProducts = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).first()
    if dbProducts:
        return dbProducts
    
    raise HTTPException(status_code=404, detail="Product not found")

@app.post("/product")
def addProduct(product: Products):
    with products_lock:
        if any(existing.id == product.id for existing in products):
            raise HTTPException(status_code=409, detail="Product ID already exists")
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
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "pgcode", None) == UNIQUE_VIOLATION:
            raise HTTPException(status_code=409, detail="Product ID already exists") from exc
        raise
    return getDBProducts(db)

@app.put("/product")
def updateProduct(id: int, product: Products):
    if product.id != id:
        raise HTTPException(status_code=400, detail="Product ID cannot change")
    with products_lock:
        for index, existing in enumerate(products):
            if existing.id == id:
                products[index] = product
                return product
    raise HTTPException(status_code=404, detail="Product not found")

@app.put("/dbproduct")
def updateDBProduct(id: int, product: Products, db: Session = Depends(getDB)):
    if product.id != id:
        raise HTTPException(status_code=400, detail="Product ID cannot change")
    updated = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).update({
        "title": product.title,
        "price": product.price,
        "quantity": product.quantity,
    })
    db.commit()
    if updated:
        return "Updated successfully"

    raise HTTPException(status_code=404, detail="Product not found")

@app.delete("/product")
def deleteProduct(id: int):
    with products_lock:
        for index, product in enumerate(products):
            if product.id == id:
                del products[index]
                return "Deleted successfully"
    raise HTTPException(status_code=404, detail="Product not found")


@app.delete("/dbproduct")
def deleteDBProduct(id: int, db : Session = Depends(getDB)):
    deleted = db.query(DatabaseProduct).filter(DatabaseProduct.id == id).delete()
    db.commit()
    
    if deleted:
        return "Deleted successfully"

    raise HTTPException(status_code=404, detail="Product not found")
