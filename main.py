from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional, List

#jwt authentication
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta

#Security config
SECRET_KEY = "mywebsitesecuritykey"
ALGORITHM = "HS256"
TOKEN_EXPIRES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


app = FastAPI(title="My API For practicing SQL",
    version="1.0.0",
    description="A simple API with CRUD operations")

#setup database
DATABASE_URL = "sqlite:///./users.db"
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread':False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

#setup model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String,nullable=False, index=True)
    email = Column(String,nullable=False, unique=True, index=True)
    role = Column(String, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True) 

Base.metadata.create_all(bind=engine)

#Api models
class UserCreate(BaseModel):
    name: str
    email: str
    role: str
    password: str

class userResponse(BaseModel):
    id:int
    name: str
    email: str
    role: str
    is_active: bool
    class Config:
        from_attributes = True

#new pydantic model
class userLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None 

#security functions
def verify_pwd(plain_pwd:str, hashed_pwd:str) -> bool:
    return pwd_context.verify(plain_pwd, hashed_pwd)

def get_hashed_pwd(password:str) -> str:
    return pwd_context.hash(password)

def create_access_token(data:dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
     
def verify_token(token:str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"www-Authenticate":"Bearer"}
            )
        token_data = TokenData(email=email)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"www-Authenticate":"Bearer"}
        )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
get_db()

#auth dependencies
def get_current_user(token:str = Depends(oauth2_scheme), db:Session = Depends(get_db)):
    token_data = verify_token(token)
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User Do not exist",
            headers={"www-Authenticate":"Bearer"}
        )
    return user

def get_current_active_user(current_user:User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

#auth endpoints 
@app.post("/regiter", response_model=userResponse)
def register(user:UserCreate, db:Session = Depends(get_db)):
    #check if user exists
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="User already registered")
    
    #hash password
    hashed_pwd = get_hashed_pwd(user.password)
    db_user = User(
        name=user.name,
        email=user.email,
        role=user.role,
        password=hashed_pwd
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user  

@app.post("/token", response_model=Token)
def login_access_toke(form_data: OAuth2PasswordRequestForm = Depends(), db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_pwd(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"www-Authenticate":"Bearer"}
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token_expires = timedelta(minutes=TOKEN_EXPIRES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/profile", response_model=userResponse)
def get_profile(current_user: User = Depends(get_current_active_user)):
    return current_user

@app.get("/verify-token")
def verify_token_endpoint(current_user: User = Depends(get_current_active_user)):
   return {
       "valid": True,
       "user":{
           "id": current_user.id,
           "name": current_user.name,
           "email": current_user.email,
           "role": current_user.role        
       }
    }

#fetch all data
@app.get("/users/", response_model=List[userResponse])
def get_all_users(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return db.query(User).all()

#fetch one user
@app.get("/users/{user_id}", response_model=userResponse)
def get_user(user_id:int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

#create a user
@app.post("/users/", response_model=userResponse)
def create_user(user: UserCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="User already registered")
    #create new user
    hashed_pwd = get_hashed_pwd(user.password)
    user.password = hashed_pwd
    new_user = User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

#update a user
@app.put("/users/{user_id}", response_model=userResponse)
def update_user(user_id: int, update_user: UserCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_user.name = update_user.name
    db_user.email = update_user.email
    db_user.role = update_user.role
    
    db.commit()
    db.refresh(db_user)
    return db_user


#delete a user
@app.delete("/users/{user_id}")
def delete_user(user_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    if db_user.id == current_user.id:
        raise HTTPException(status_code=404, detail="Tou can not delete by userself")
    
    db.delete(db_user)
    db.commit()
    return {"message": "User deleted successfully"}

