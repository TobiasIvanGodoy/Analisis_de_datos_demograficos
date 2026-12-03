"""
INTEGRANTES DEL GRUPO: Tobías Godoy, Noelia Malisia y Celeste Pérez Ben
"""
"""
Código para generar el gráfico v: Distribución de establecimientos de salud
"""


import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import duckdb as dd


# Cargar tablas
departamento = pd.read_csv(
    "departamento.csv",
    sep=",",
    encoding="utf-8"
)

instituciones = pd.read_csv(
    "Instituciones.csv",
    sep=",",
    encoding="utf-8"
)

jurisdiccion = pd.read_csv(
    "jurisdiccion.csv",
    sep=",",
    encoding="utf-8"
)

# obtener instituciones por departamento por jurisdiccion

instituciones_por_departamento = dd.query( 
    """SELECT
        j.jurisdiccion AS nombre_jurisdiccion,
        i.departamento_id,
        i.departamento_nombre,              
        COUNT (i.establecimiento_id) AS instituciones_por_departamento
    FROM instituciones AS i
    LEFT JOIN departamento AS d
        ON i.departamento_id = d.id AND i.departamento_nombre = d.nombre
    LEFT JOIN jurisdiccion j
        ON d.provincia_id = j.id
    GROUP BY
        j.jurisdiccion,
        i.departamento_id,
        i.departamento_nombre,              
        
     """).df()
     
# boxplot
orden_jurisdicciones = sorted(
    instituciones_por_departamento["nombre_jurisdiccion"].unique()
)

sns.set_style("whitegrid")

plt.figure(figsize=(12, 6))

sns.boxplot(
    data=instituciones_por_departamento,
    x="nombre_jurisdiccion",
    y="instituciones_por_departamento",
    order=orden_jurisdicciones,
    palette="Set2"
)

plt.xlabel("Jurisdicción")
plt.ylabel("Establecimientos de salud por departamento")
plt.title("Distribución de establecimientos de salud por departamento según jurisdicción")

plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("grafico_v_distribucion_establecimientos_salud.jpg")
plt.show()

