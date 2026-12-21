import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "")
ALGORITMO = "HS256"
MINUTOS_TOKEN = 60

if len(SECRET_KEY) < 32:
    raise RecursionError("Falta SECRET_KEY en el archivo .env (minimo 32 caracteres)")

def encriptar_password(password):
    return bcrypt.hashpw(password.encode("utf-8")[:72], bcrypt.gensalt()).decode("utf-8")

def verificar_password(password, password_hash):
    return bcrypt.checkpw(password.encode("utf-8")[:72], password_hash.encode("utf-8"))

def crear_token(usuario_id, rol):
    vence = datetime.now(timezone.utc) + timedelta(minutes=MINUTOS_TOKEN)
    datos = {"sub": str(usuario_id), "rol": rol, "exp": vence}
    return jwt.encode(datos, SECRET_KEY, algorithm=ALGORITMO)

def leer_token(token):
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITMO])
