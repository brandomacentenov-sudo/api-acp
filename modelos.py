import math
from typing import Literal

from pydantic import BaseModel, Field, model_validator

class DatosACP(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    variables: list[str] = Field(..., min_length=2, max_length=30)         # minimo 2 variables
    datos: list[list[float]] = Field(..., min_length=5, max_length=2000)   # minimo 5 observaciones

    # Validaciones que dependen de varios campos a la vez
    @model_validator(mode="after")
    def revisar_datos(self):
        p = len(self.variables)
        if len(set(self.variables)) != p:
            raise ValueError("Los nombres de las variables no pueden repetirse")
        for i, fila in enumerate(self.datos, start=1):
            if len(fila) != p:
                raise ValueError(f"La fila {i} tiene {len(fila)} valores y hay {p} valores")
            for x in fila:
                if not math. isfinite(x) or abs(x) > 1e9:
                    raise ValueError(f"La fila {i} tiene un valor no permitido")
        if len(self.datos) <= p:
            raise ValueError("Cantidad insuficiente de observaciones: debe haber más filas que variables")
        return self

class NuevoNombre(BaseModel):
    nombre: str = Field(...,min_length=1, max_length=100)


class Login(BaseModel):
    usuario: str = Field(...,min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=200)

class NuevoUsuario(BaseModel):
    usuario: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=200)
    rol: Literal["admin", "usuario"] = "usuario"