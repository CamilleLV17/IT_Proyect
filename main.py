from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import uvicorn


from . import models, schemas, crud, auth
from .database import SessionLocal, engine


models.Base.metadata.create_all(bind=engine)


app = FastAPI(title="auth-service")


# Dependency
def get_db():
db = SessionLocal()
try:
yield db
finally:
db.close()


@app.post('/register', response_model=schemas.UserOut)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
user = crud.get_user_by_email(db, user_in.email)
if user:
raise HTTPException(400, "Email already registered")
return crud.create_user(db, user_in)


@app.post('/token', response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
user = crud.authenticate_user(db, form_data.username, form_data.password)
if not user:
raise HTTPException(401, "Incorrect credentials")
access_token = auth.create_access_token(data={"sub": str(user.id)})
return {"access_token": access_token, "token_type": "bearer"}


if __name__ == '__main__':
uvicorn.run(app, host='0.0.0.0', port=8000)
