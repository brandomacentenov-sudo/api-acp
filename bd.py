import json
import sqlite3
from datetime import datetime, timezone

ARCHIVO_BD = "datos.db"

def conectar():
    conexion = sqlite3.connect(ARCHIVO_BD)
    conexion.row_factory = sqlite3.Row
    return conexion

def leer(sql, parametros=()):
    conexion = conectar()
    try:
        filas = conexion.execute(sql, parametros) . fetchall()
    finally:
        conexion.close()
    return [dict(fila) for fila in filas]

def escribir(sql, parametros=()):
    conexion = conectar()
    try:
        cursor = conexion.execute(sql, parametros)
        conexion.commit()
        return cursor.lastrowid
    finally:
        conexion.close()

def crear_tablas():
    escribir("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    """)
    escribir("""
        CREATE TABLE IF NOT EXISTS analisis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            Fecha TEXT NOT NULL,
            datos TEXT NOT NULL,
            resultados TEXT NOT NULL
        )
    """)
def ahora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def guardar_analisis(usuario_id, nombre, datos, resultados):
    return escribir(
        "INSERT INTO analisis (usuario_id, nombre, fecha, datos, resultados) "
        "VALUES (?, ?, ?, ?, ?)",
        (usuario_id, nombre, ahora(), json.dumps(datos), json.dumps(resultados)),
    )

def listar_analisis(usuario_id=None):
    if usuario_id is None:
        return leer("SELECT id, usuario_id, nombre, fecha FROM analisis ORDER BY id DESC")
    return leer(
        "SELECT id, usuario_id, nombre, fecha FROM analisis "
        "WHERE usuarios_id = ? ORDER BY id DESC",
        (usuario_id,),
    )

def obtener_analisis(analisis_id):
    filas = leer("SELECT * FROM analisis WHERE id = ?", (analisis_id,))
    if not filas:
        return None
    analisis = filas[0]
    analisis["datos"] = json.loads(analisis["datos"])
    analisis["resultados"] = json.loads(analisis["resultados"])
    return analisis

def renombrar_analisis(analisis_id, nombre):
    escribir("UPDATE analisis SET nombre = ? WHERE id = ?", (nombre, analisis_id))

def borrar_analisis(analisis_id):
    escribir("DELETE FROM analisis WHERE id = ?", (analisis_id,))


def crear_usuario(usuario, password_hash, rol):
    return escribir(
        "INSERT INTO usuarios (usuario, password_hash, rol) VALUES (?, ?, ?)",
        (usuario, password_hash, rol),
    )

def buscar_usuario(usuario):
    filas = leer("SELECT * FROM usuarios WHERE usuario = ?", (usuario,))
    return filas[0] if filas else None

def buscar_usuario_por_id(usuario_id):
    filas = leer("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    return filas[0] if filas else None

def listar_usuarios():
    return leer("SELECT id, usuario, rol FROM usuarios ORDER BY id")

def borrar_usuarios(usuarios_id):
    escribir("DELETE FROM usuarios WHERE id = ?", (usuarios_id,))
    