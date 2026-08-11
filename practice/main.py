from fastapi import FastAPI, Path, Query, Depends, Header, Request, status, HTTPException
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import create_engine
from database.userModel import User, Base
from models.userCreate import UserCreate
from fastapi.middleware.cors import CORSMiddleware
import time

dbURL = "postgresql://postgres:12345@localhost:5432/test"
dbEngine = create_engine(dbURL)
session = sessionmaker(bind=dbEngine)
app = FastAPI(title="FastAPI Practice")
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:3000"])
users = []
Base.metadata.create_all(bind=dbEngine)

@app.middleware("http")
async def logger(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    print(response.status_code)
    print(time.time() - start)
    return response

def dbConnect():
    db = session()
    try:
        yield db
    finally:
        db.close()

def logger(request: Request):
    start_time = time.time()
    print("=" * 50)
    print("Incoming Request")
    print(f"Method : {request.method}")
    print(f"URL    : {request.url}")
    print(f"Headers: {dict(request.headers)}")

    yield
    
    process_time = time.time() - start_time
    print(f"Time Taken  : {process_time:.4f} seconds")
    print("=" * 50)

@app.get("/", status_code=status.HTTP_200_OK, dependencies=[Depends(logger)])
async def server(req: Request, user_agent: str = Header(default=None)):
    body = await req.body()

    return {
        "user_agent": user_agent,
        "headers": dict(req.headers),
        "method": req.method,
        "url": str(req.url),
        "body": body.decode("utf-8")
    }

@app.post("/users", status_code=status.HTTP_201_CREATED)
def createuser(user: UserCreate, db: Session = Depends(dbConnect)):
    users.append(user)
    return {
        "message": "User created successfully",
        "user": user
    }

@app.post("/dbusers", status_code=status.HTTP_201_CREATED)
def createuser(user: UserCreate, db: Session = Depends(dbConnect),  _: None = Depends(logger)):
    db_user = User(
        id=user.id,
        username=user.username,
        password=user.password,
        currpassword=user.currpassword
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not create user: {e}"
        )

    return db_user

@app.get("/dbusers/{id}")
def createuser(id: int, db: Session = Depends(dbConnect)):
    userData = db.query(User).filter(User.id == id).first()
    return userData

@app.get("/users/{id}")
def test(id: int = Path(), q: str = Query(min_length=1, max_length=10)):
    print(q)
    for user in users:
        if user.id == id:
            return user

    return {"message": "User not found"}


@app.put("/dbusers/{id}")
def createuser(id: int, user: UserCreate, db: Session = Depends(dbConnect)):
    userData = db.query(User).filter(User.id == id).update({
        User.username: user.username,
        User.password: user.password,
        User.currpassword: user.currpassword
    })

    db.commit()

    return {"message": "Updated successfully"}
    

@app.delete("/dbusers/{id}")
def createuser(id: int, db: Session = Depends(dbConnect)):
    db.query(User).filter(User.id == id).delete()
    db.commit()

    return {"message": "Deleted"}
