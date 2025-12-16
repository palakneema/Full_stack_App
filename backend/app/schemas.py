# from pydantic import BaseModel

# class TodoCreate(BaseModel):
#     title: str

# class TodoResponse(BaseModel):
#     id: int
#     title: str
#     completed: bool

#     class Config:
#         orm_mode = True
# class TodoUpdate(BaseModel):
#     title: str | None = None
#     completed: bool | None = None
# class UserCreate(BaseModel):
#     username: str
#     password: str

# class UserLogin(BaseModel):
#     username: str
#     password: str


from pydantic import BaseModel

# ---------- TODO SCHEMAS ----------
class TodoCreate(BaseModel):
    title: str

class TodoUpdate(BaseModel):
    title: str | None = None
    completed: bool | None = None

class TodoResponse(BaseModel):
    id: int
    title: str
    completed: bool

    class Config:
        orm_mode = True


# ---------- AUTH SCHEMAS ----------
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str
