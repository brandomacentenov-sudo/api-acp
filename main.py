import os

import jwt
from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import bd
import seguridad
from acp import calcular_acp
from modelos import DatosACP, Login, NuevoNombre, NuevoUsuario
from respuestas import ErrorAPI, registrar_manejadores, respuesta_ok

app = FastAPI(title="API de ACP")
registrar_manejadores(app)
esquema = HTTPBearer(auto_error=False)

# PREPARA LA BASE DE DATOS Y LAS CUENTAS INICIALES

def preparar_bd():
    bd.crear_tablas()
    cuentas = [
        ("admin", os.getenv("ADMIN_PASSWORD"), "admin"),
        ("usuario", os.getenv("USER_PASSWORD"), "usuario"),
    ]
    for nombre, password, rol in cuentas:
        if password and bd.buscar_usuario(nombre) is None:
            bd.crear_usuario(nombre, seguridad.encriptar_password(password), rol)

preparar_bd()

# CONTROL DE ACCESO

def usuario_actual(credenciales: HTTPAuthorizationCredentials = Depends(esquema)):
    if credenciales is None:
        raise ErrorAPI(404, "Falta el token de acceso. Inicia sesión en /login")
    try:
        datos = seguridad.leer_token(credenciales.credentials)
    except jwt.InvalidTokenError:
        raise ErrorAPI(401, "Token inválido o vencido")
    usuario = bd.buscar_usuario_por_id(int(datos["sub"]))
    if usuario is None:
        raise ErrorAPI(401, "El usuario del token ya no existe")
    return usuario

def solo_admin(usuario: dict = Depends(usuario_actual)):
    if usuario["rol"] != "admin":
        raise ErrorAPI(403, "No tiene permisos para esta acción")
    return usuario

# RUTAS

@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse("static/index.html")

@app.post("/login")
def login(entrada: Login):
    usuario = bd.buscar_usuario(entrada.usuario)
    if usuario is None or not seguridad.verificar_password(
            entrada.password,usuario["password_hash"]):
        raise ErrorAPI(401, "Usuario o contraseña incorrectos")
    token = seguridad.crear_token(usuario["id"], usuario["rol"])
    return respuesta_ok("Inicio de secion correcto", {
        "token": token,
        "tipo": "bearer",
        "usuario": usuario["usuario"],
        "rol": usuario["rol"],
    })

@app.post("/acp", status_code=201)
def ejecutar_analisis(entrada: DatosACP, usuario: dict = Depends(usuario_actual)):
    try:
        resultados = calcular_acp(entrada.variables, entrada.datos)
    except ValueError as error:
        raise ErrorAPI(422, "Error durante el procesamiento estadistico",
                       [{"campo": "datos", "detalle": str(error)}])
    analisis_id = bd.guardar_analisis(usuario["id"], entrada.nombre, entrada.datos, resultados)
    resultados["id_analisis"] = analisis_id
    return respuesta_ok("Análisis realizado y guardado correctamente", resultados, 201)

def buscar_analisis_permitido(analisis_id, usuario):
    analisis = bd.obtener_analisis(analisis_id)
    if analisis is None:
        raise ErrorAPI(404, "El analisis no existe")
    if usuario["rol"] != "admin" and analisis["usuario_id"] != usuario["id"]:
        raise ErrorAPI(403, "No tiene permisos para este análisis")
    return analisis


@app.get("/analisis")
def listar(usuario: dict = Depends(usuario_actual)):
    if usuario["rol"] == "admin":
        lista = bd.listar_analisis()
    else:
        lista = bd.listar_analisis(usuario["id"])
    return respuesta_ok("Historial de análisis", lista)


@app.get("/analisis/{analisis_id}")
def ver_analisis(analisis_id: int, usuario: dict = Depends(usuario_actual)):
    return respuesta_ok("Análisis encontrado", buscar_analisis_permitido(analisis_id, usuario))


@app.put("/analisis/{analisis_id}")
def renombrar(analisis_id: int, entrada: NuevoNombre, usuario: dict = Depends(usuario_actual)):
    buscar_analisis_permitido(analisis_id, usuario)
    bd.renombrar_analisis(analisis_id, entrada.nombre)
    return respuesta_ok("Nombre actualizado")


@app.delete("/analisis/{analisis_id}")
def borrar(analisis_id: int, usuario: dict = Depends(usuario_actual)):
    buscar_analisis_permitido(analisis_id, usuario)
    bd.borrar_analisis(analisis_id)
    return respuesta_ok("Análisis eliminado")

# GESTION DE USUARIOS (SOLO ADMIN)

@app.get("/usuarios")
def ver_usuarios(admin: dict = Depends(solo_admin)):
    return respuesta_ok("Lista de ususarios", bd.listar_usuarios())


@app.post("/usuarios", status_code=201)
def nuevo_usuario(entrada: NuevoUsuario, admin: dict = Depends(solo_admin)):
    if bd.buscar_usuario(entrada.usuario) is not None:
        raise ErrorAPI(409, "El usuario ya existe")
    bd.crear_usuario(entrada.usuario, seguridad.encriptar_password(entrada.password), entrada.rol)
    return respuesta_ok("Usuario creado", None, 201)


@app.delete("/usuarios/{usuario_id}")
def eliminar_usuario(usuario_id: int, admin: dict = Depends(solo_admin)):
    if usuario_id == admin["id"]:
        raise ErrorAPI(400, "No puede eliminar su propia cuenta")
    if bd.buscar_usuario_por_id(usuario_id) is None:
        raise ErrorAPI(404, "El ususario no existe")
    bd.borrar_usuarios(usuario_id)
    return respuesta_ok("Usuario eliminado")