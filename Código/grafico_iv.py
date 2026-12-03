"""
INTEGRANTES DEL GRUPO: Tobías Godoy, Noelia Malisia y Celeste Pérez Ben
"""
"""
Código para generar el gráfico iv: Defunciones por edad y sexo
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import duckdb as dd

# carga de tablas    
defunciones = pd.read_csv(
    "defunciones_limpio.csv",
    sep=",",
    encoding="utf-8"
)

poblacion = pd.read_csv(
    "poblacion.csv",
    sep=";",
    encoding="latin-1"
)


# data frame de cantidad de habitantes por grupo_edad según censo 2022 
habitantes_edad = dd.query( 
    """SELECT
        grupo_edad,
        SUM(valor) AS cantidad_habitantes
    FROM poblacion
    WHERE anio_censo = 2022
    GROUP BY grupo_edad
        
     """).df()
     
# join defunciones con habitantes_edad
df_join = dd.query( 
    """SELECT
    d.Sexo,
    d.grupo_edad,
    d.cantidad_casos,
    h.cantidad_habitantes,
    d.cantidad_casos/h.cantidad_habitantes AS tasa
    FROM (
        SELECT
            Sexo,
            grupo_edad,
            SUM(cantidad_casos) AS cantidad_casos
        FROM defunciones
        WHERE anio = '2022'
        GROUP BY Sexo, grupo_edad
        ) AS d
    LEFT JOIN habitantes_edad AS h
    USING (grupo_edad)
    ORDER BY d.grupo_edad, d.Sexo
                
     """).df()
     
# filtrar df_plot para graficar
df_plot = df_join[df_join["Sexo"].isin(["masculino", "femenino"])] # filtrar sexo sin especificar
df_plot = df_plot[df_plot["grupo_edad"] != "06.Sin especificar"]    # filtrar grupo etario sin especificar

# reemplazar nombres de grupos etarios para graficar
mapa_edades = {
    "01.De 0 a 14 anios": "0-14",
    "02.De 15 a 34 anios": "15-34",
    "03.De 35 a 54 anios": "35-54",
    "04.De 55 a 74 anios": "55-74",
    "05.De 75 anios y mas": ">75"
}

df_plot["grupo_edad"] = df_plot["grupo_edad"].map(mapa_edades)

# cálculo de porcentaje para graficar

df_plot["porcentaje"] = df_plot["tasa"]*100

# gráfico de líneas

paleta_sexo = {
    "femenino": "#af7aa1",
    "masculino": "#4e79a7"
}

sns.set_style("whitegrid")

plt.figure(figsize=(8, 5))

sns.lineplot(
    data=df_plot,
    x="grupo_edad",
    y="porcentaje",
    hue="Sexo",
    marker="o",
    palette= paleta_sexo
    
)

plt.xlabel("Grupo etario")
plt.ylabel("% de defunciones en cada grupo etario")
plt.title("Porcentaje de defunciones por grupo etario y sexo en 2022")
plt.legend(title="Sexo")

plt.tight_layout()
plt.savefig("grafico_iv_defunciones_por_edad_y_sexo.jpg")
plt.show()

