# from fastapi import FastAPI, Depends, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy.orm import Session
# from .auth import hash_password, verify_password, create_access_token

# from . import models, schemas
# from .database import engine, get_db

# models.Base.metadata.create_all(bind=engine)

# app = FastAPI()

# # ✅ CORS CONFIGURATION (THIS IS THE FIX)
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.get("/")
# def read_root():
#     return {"message": "Hello, We are going to make TO DO APP!"}

# @app.post("/todos", response_model=schemas.TodoResponse)
# def create_todo(todo: schemas.TodoCreate, db: Session = Depends(get_db)):
#     db_todo = models.Todo(title=todo.title)
#     db.add(db_todo)
#     db.commit()
#     db.refresh(db_todo)
#     return db_todo

# @app.get("/todos", response_model=list[schemas.TodoResponse])
# def read_todos(db: Session = Depends(get_db)):
#     return db.query(models.Todo).all()

# @app.put("/todos/{todo_id}", response_model=schemas.TodoResponse)
# def update_todo(
#     todo_id: int,
#     todo: schemas.TodoUpdate,
#     db: Session = Depends(get_db),
# ):
#     db_todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()

#     if not db_todo:
#         raise HTTPException(status_code=404, detail="Todo not found")

#     if todo.title is not None:
#         db_todo.title = todo.title

#     if todo.completed is not None:
#         db_todo.completed = todo.completed

#     db.commit()
#     db.refresh(db_todo)
#     return db_todo

# @app.delete("/todos/{todo_id}")
# def delete_todo(todo_id: int, db: Session = Depends(get_db)):
#     db_todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()

#     if not db_todo:
#         raise HTTPException(status_code=404, detail="Todo not found")

#     db.delete(db_todo)
#     db.commit()
#     return {"message": "Todo deleted successfully"}
# @app.post("/register")
# def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
#     existing = db.query(models.User).filter(models.User.username == user.username).first()
#     if existing:
#         raise HTTPException(status_code=400, detail="User already exists")

#     new_user = models.User(
#         username=user.username,
#         hashed_password=hash_password(user.password)
#     )
#     db.add(new_user)
#     db.commit()
#     return {"message": "User registered successfully"}

# @app.post("/login")
# def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
#     db_user = db.query(models.User).filter(models.User.username == user.username).first()
#     if not db_user or not verify_password(user.password, db_user.hashed_password):
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     token = create_access_token({"sub": user.username})
#     return {"access_token": token, "token_type": "bearer"}
# ================================
# main.py
# ================================

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

# Import local modules
from . import models, schemas
from .database import engine, get_db
from .auth import hash_password, verify_password, create_access_token

# --------------------------------
# Create database tables
# --------------------------------
models.Base.metadata.create_all(bind=engine)

# --------------------------------
# Create FastAPI app
# --------------------------------
app = FastAPI()

# --------------------------------
# Enable CORS (Frontend → Backend)
# --------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------
# ROOT ENDPOINT (IMPORTANT)
# --------------------------------
@app.get("/")
def root():
    """
    This endpoint prevents 404 error
    when opening http://127.0.0.1:8000
    """
    return {"message": "FastAPI backend is running 🚀"}

# --------------------------------
# REGISTER USER
# --------------------------------
@app.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if username already exists
    existing_user = (
        db.query(models.User)
        .filter(models.User.username == user.username)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    # Hash password before saving
    new_user = models.User(
        username=user.username,
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}

# --------------------------------
# LOGIN USER
# --------------------------------
@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    # Find user in DB
    db_user = (
        db.query(models.User)
        .filter(models.User.username == user.username)
        .first()
    )

    # Validate username & password
    if not db_user or not verify_password(
        user.password,
        db_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Create JWT token
    token = create_access_token(
        {"sub": db_user.username}
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }

# --------------------------------
# CREATE TODO
# --------------------------------
@app.post("/todos", response_model=schemas.TodoResponse)
def create_todo(
    todo: schemas.TodoCreate,
    db: Session = Depends(get_db)
):
    db_todo = models.Todo(title=todo.title)

    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)

    return db_todo

# --------------------------------
# GET ALL TODOS
# --------------------------------
@app.get("/todos", response_model=list[schemas.TodoResponse])
def read_todos(db: Session = Depends(get_db)):
    return db.query(models.Todo).all()

# --------------------------------
# UPDATE TODO
# --------------------------------
@app.put("/todos/{todo_id}", response_model=schemas.TodoResponse)
def update_todo(
    todo_id: int,
    todo: schemas.TodoUpdate,
    db: Session = Depends(get_db),
):
    db_todo = (
        db.query(models.Todo)
        .filter(models.Todo.id == todo_id)
        .first()
    )

    if not db_todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    # Update fields if provided
    if todo.title is not None:
        db_todo.title = todo.title

    if todo.completed is not None:
        db_todo.completed = todo.completed

    db.commit()
    db.refresh(db_todo)

    return db_todo

# --------------------------------
# DELETE TODO
# --------------------------------
@app.delete("/todos/{todo_id}")
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db)
):
    db_todo = (
        db.query(models.Todo)
        .filter(models.Todo.id == todo_id)
        .first()
    )

    if not db_todo:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    db.delete(db_todo)
    db.commit()

    return {"message": "Todo deleted successfully"}
