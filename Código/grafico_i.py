"""
INTEGRANTES DEL GRUPO: Tobías Godoy, Noelia Malisia y Celeste Pérez Ben
"""
"""
Código para generar el gráfico i: Población por jurisdicción
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import duckdb as dd

# Cargar tablas
id_jurisdicciones = pd.read_csv(
    "id_jurisdicciones.csv",
    sep=";",
    encoding="latin1"
)

poblacion = pd.read_csv(
    "poblacion.csv",
    sep=";",
    encoding="latin1"
)

# Join de tablas para el nombre de las jurisdicciones
df_plot= dd.query(
    """SELECT
        p.anio_censo,
        p.id_jurisdiccion,
        j.nombre,
        SUM(p.valor) AS valor
    FROM poblacion AS p
    LEFT JOIN id_jurisdicciones AS j
        ON p.id_jurisdiccion = j.id_jurisdiccion
    GROUP BY
        p.anio_censo,
        p.id_jurisdiccion,
        j.nombre
     """).df()
df_plot.loc[df_plot["nombre"] == "Ciudad Autónoma de Buenos Aires", "nombre"] = "CABA" # abreviar para mejorar las proporciones del gráfico
df_plot.loc[df_plot["nombre"] == "Tierra del Fuego, Antártida e Islas del Atlántico Sur", "nombre"] = "Tierra del Fuego"

df_plot["valor_en_millones"] = df_plot["valor"]/1000000 # para escala en millones de habitantes

# Ordenar jurisdicciones según valor 2022 para graficar
orden_2022 = (
    df_plot[df_plot["anio_censo"] == 2022]
    .sort_values("valor", ascending=False)["nombre"]
    .tolist()
)

# gráfico de barras
df_plot["anio_censo"] = pd.Categorical(
    df_plot["anio_censo"],
    categories=[2022, 2010],
    ordered=True
)

# Gráfico de barras
plt.figure(figsize=(10, 8))

sns.barplot(
    data=df_plot,
    x="valor_en_millones",
    y="nombre",
    hue="anio_censo",
    order=orden_2022,     
    orient="h",
    errorbar=None
)

plt.xlabel("Millones de habitantes")
plt.ylabel("Jurisdicción")
plt.title("Población por jurisdicción")
plt.legend(title="Año censo")
plt.ticklabel_format(axis="x", style="plain")
plt.tight_layout()


plt.savefig("grafico_i_poblacion_por_jurisdiccion.jpg")

plt.show()