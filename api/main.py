from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from minio import Minio
import os

app = FastAPI()

DATABASE_URL = "postgresql://postgres:postgres@postgres:5432/usersdb"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
    photo = Column(String)

Base.metadata.create_all(engine)

minio_client = Minio(
    "minio:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

bucket = "photos"

if not minio_client.bucket_exists(bucket):
    minio_client.make_bucket(bucket)


# ======================
# CREATE USER
# ======================

@app.post("/users")
async def create_user(
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    file_name = f"{name}_{photo.filename}"

    minio_client.put_object(
        bucket,
        file_name,
        photo.file,
        length=-1,
        part_size=10*1024*1024
    )

    db = SessionLocal()

    user = User(
        name=name,
        email=email,
        photo=file_name
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "User created", "id": user.id}


# ======================
# GET ALL USERS
# ======================

@app.get("/users")
def get_users():
    db = SessionLocal()
    users = db.query(User).all()
    return users


# ======================
# GET USER BY ID
# ======================

@app.get("/users/{id}")
def get_user(id: int):
    db = SessionLocal()
    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


# ======================
# UPDATE USER
# ======================

@app.put("/users/{id}")
async def update_user(
    id: int,
    name: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(None)
):

    db = SessionLocal()
    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.name = name
    user.email = email

    # jika upload foto baru
    if photo:

        # hapus foto lama
        if user.photo:
            try:
                minio_client.remove_object(bucket, user.photo)
            except:
                pass

        file_name = f"{name}_{photo.filename}"

        minio_client.put_object(
            bucket,
            file_name,
            photo.file,
            length=-1,
            part_size=10*1024*1024
        )

        user.photo = file_name

    db.commit()

    return {"message": "User updated"}


# ======================
# DELETE USER
# ======================

@app.delete("/users/{id}")
def delete_user(id: int):

    db = SessionLocal()
    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # hapus foto di MinIO
    if user.photo:
        try:
            minio_client.remove_object(bucket, user.photo)
        except:
            pass

    db.delete(user)
    db.commit()

    return {"message": "User deleted"}
