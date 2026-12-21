import numpy as np

def calcular_acp(variables, datos):
    # Matriz de datos: cada fila es una observacion y cada columna una variable
    X = np.array(datos, dtype=float)
    n, p = X.shape                   # n = observaciones, p = variables

    # Paso 1. Estandarizar (media 0 y desviación 1)
    desviacion = X.std(axis=0, ddof=1)
    if np.any(desviacion == 0):
        raise ValueError("Hay una variable con todos los valores iguales; no se puede analizar")
    Z = (X - X.mean(axis=0))/desviacion

    # Paso 2. Matriz de correlaciones entre las variables
    R = np.corrcoef(X, rowvar=False)

    # Paso 3. Valores propios (cuánta infromación tiene cada eje) y vectores propios (su dirección)
    valores, vectores = np.linalg.eigh(R)

    # Paso 4. Ordenar de mayor a menor (el primer componente explica más)
    orden = np.argsort(valores)[::-1]
    valores = valores[orden]
    vectores = vectores[:, orden]

    # Paso 5. Porcentaje de varizanza que explica cada componente
    porcentaje = valores / valores.sum() * 100
    acumulado = np.cumsum(porcentaje)

    # Paso 6. Cuántos componentes retener: criterio de Kaiser (valor propio mayor que 1)
    k = max(int(np.sum(valores > 1)), 1)

    # Paso 7. Cargas (relación variable-componente) y puntuaciones (datos en los nuevos ejes)
    cargas = vectores * np.sqrt(valores)
    puntuaciones = Z @ vectores[:, :k]

    nombres = [f"CP{i + 1}" for i in range(p)]
    return{
        "n_observaciones": n,
        "n_variables": p,
        "componentes_retenidos": k,
        "matriz_correlaciones": np.round(R, 4).tolist(),
        "valores_propios": [
            {
                "componente": nombres[i],
                "valor_propio": round(float(valores[i]), 4),
                "varianza_pct": round(float(porcentaje[i]), 2),
                "acumulada_pct": round(float(acumulado[i]), 2),
            }
            for i in range(p)
        ],
        "cargas": {
            variables[i]: {nombres[j]: round(float(cargas[i, j]), 4) for j in range(k)}
            for i in range(p)
        },
        "puntuaciones": np.round(puntuaciones, 4).tolist(),
        "conclusion": (
            f"Se retienen {k} componente(s) con el criterio de Kaiser; "
            f"explican el {acumulado[k - 1]: .2f}% de la variabilidad total"
        ),
    }

# Prueba ráida: se ejecuta solo si corres "python acp.py"
if __name__ == "__main__":
    datos = [[14, 13, 10, 11], [16, 15, 9, 10], [8, 9, 15, 16], [10, 11, 17, 15],
             [12, 12, 12, 13], [18, 17, 8, 9], [7, 8, 14, 15], [13, 12, 11, 12]]
    resultado = calcular_acp(["Mate", "Física", "Lectura", "Redacción"], datos)
    print(resultado["conclusion"])
    for fila in resultado["valores_propios"]:
        print(fila)