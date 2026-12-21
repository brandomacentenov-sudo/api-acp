import sqlite3

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

class ErrorAPI(Exception):
    """Error que lanzamos nosotros: lleva codigo HTTP, mensaje y detalles."""

    def __init__(self, codigo, mensaje, errores=None):
        self.codigo = codigo
        self.mensaje = mensaje
        self.errores = errores or []

def respuesta_ok(mensaje, resultados=None, codigo=200):
        contenido = {
            "estado": "success",
            "mensaje": mensaje,
            "resultados": resultados,
        }
        return JSONResponse(status_code=codigo, content=contenido)

def respuesta_error(codigo, mensaje, errores=None):
        contenido = {
            "estado": "error",
            "mensaje": mensaje,
            "errores": errores or [],
        }
        return JSONResponse(status_code=codigo, content=contenido)
def registrar_manejadores(app):

        @app.exception_handler(ErrorAPI)
        async def error_propio(request, error):
            return respuesta_error(error.codigo, error.mensaje, error.errores)

        @app.exception_handler(RequestValidationError)
        async def error_validacion(request, error):
            detalles = []
            for e in error.errors():
                campo = ".".join(str(x) for x in e["loc"][1:]) or "datos"
                if e["type"] == "missing":
                    texto = "Campo Obligatorio"
                elif e["type"] == "too_short":
                    texto = f"Cantidad insuficiente (minimo {e['ctx']['min_length']})"
                elif e["type"] in ("float_parsing", "float_type"):
                    texto = "Debe ser un número"
                
                elif e["type"] == "string_too_short":
                    texto = f"Debe tene al menos {e['ctx']['min_length']} caracteres"
                elif e["type"] == "string_pattern_mismatch":
                    texto = "Valor no permitido (use admin o usuario)"
                else:
                    texto = e["msg"].replace("Value error, ", "")
                detalles.append({"campo": campo, "detalle": texto})
            return respuesta_error(422, "Los datos enviados son incorrectos", detalles)
        
        @app.exception_handler(HTTPException)
        async def error_http(request, error):
            return respuesta_error(error.status_code, "Recurso o método no válido")

        @app.exception_handler(sqlite3.Error)
        async def error_bd(request, error):
            return respuesta_error(503, "Error de conexión con la base de datos")

        @app.exception_handler(Exception)
        async def error_inesperado(request, error):
            return respuesta_error(500, "Error interno del servidor")
        