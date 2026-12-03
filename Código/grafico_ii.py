"""
INTEGRANTES DEL GRUPO: Tobías Godoy, Noelia Malisia y Celeste Pérez Ben
"""
"""
Código para generar el gráfico ii: Defunciones por causa
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import duckdb as dd


# Cargar la tabla
defunciones = pd.read_csv(
    "defunciones_limpio.csv",
    sep=",",
    encoding="utf-8"
)

# Gestinar causas de defunción:
# Abreviatura de causas. Para graficar se agrupa no por la letra del ID, sino por la descripción de la causa, ya que hay letras que pertenecen a categorías diferentes según el archivo compartido por los docentes.
# A su vez, las descripciones de las causas se abrevian y algunas categorías se unifican (i.e., del aparato circualtorio y sistema circulatorio)

consultaSQL = """SELECT DISTINCT desc_causa
                FROM defunciones
                
            """               
lista_causas = dd.query(consultaSQL).df()   # para obtener lista de desc_causa. Hay categorías con espacios al final

defunciones["desc_causa"] = defunciones["desc_causa"].str.strip() # eliminar los espacios del principio y el final de los strings
defunciones["id_causa"] = defunciones["id_causa"].str.strip()

abreviaturas_causas = { # generar diccionario para poblar la tabla de defunciones
    "Enfermedades del sistema circulatorio": "Circulatorias",
    "Tumores": "Tumores",
    "Enfermedades respiratorias": "Respiratorias",
    "Causas externas": "Externas",
    "Enfermedades infecciosas": "Infecciosas",
    "Enfermedades del aparato respiratorio": "Respiratorias",
    "Trastornos mentales":"Mentales",
    "Malformaciones congénitas, deformidades y anomalías cromosómicas": "Genéticas", 
    "Enfermedades de la sangre y de los órganos hematopoyéticos, y ciertos trastornos que afectan al mecanismo de la inmunidad":"Sangre", 
    "COVID-19":"COVID-19",
    "Accidentes y causas externas":"Accidentes",
    "Afecciones originadas en el periodo perinatal":"Perinatales", 
    "Enfermedades del sistema osteomuscular y del tejido conjuntivo":"Osteomusculares",
    "Enfermedades infecciosas y parasitarias":"Infecciosas", 
    "Enfermedades del aparato circulatorio": "Circulatorias",
    "Enfermedades del sistema genitourinario": "Genitourinarias", 
    "Enfermedades del sistema nervioso y de los órganos de los sentidos":"Sistema Nervioso",  
    "Enfermedades endocrinas, nutricionales y metabólicas":"Endócrinas y metabólicas", 
    "Enfermedades del aparato digestivo":"Digestivas",
    "Enfermedades de la piel y del tejido subcutáneo":"Dérmicas", 
    "Embarazo, parto y puerperio":"Perinatales",
    "Síntomas, signos y hallazgos anormales clínicos y de laboratorio, no clasificados en otra parte":"No clasificadas"
	
}

defunciones["abrev_causa"] = defunciones["desc_causa"].map(abreviaturas_causas) #agregar abreviaturas de causas a defunciones


nans= defunciones[defunciones["abrev_causa"].isna()]  # chequeo de NaN. Hay filas con NaN, pero cuyos id_causa no están listados en el archivo compartido por los docentes.

nans.to_csv("defunciones sin desc_causa.csv")


# Graficar: gráfico compuesto de dos subgráficos. a) con causas principales destacadas; b) sólo el resto de las causas
causas_principales = [
    "Circulatorias",
    "Respiratorias",
    "Tumores",
    "COVID-19"
]
causas_principales_ord = sorted(causas_principales)

fig, axes = plt.subplots(2, 1, figsize=(12, 10), sharex=True)

## a) Causas principales
sns.lineplot(
    data=defunciones,
    x="anio",
    y="cantidad_casos",
    hue="abrev_causa",
    estimator="sum",
    errorbar=None,
    palette=["lightgray"],
    linewidth=1,
    legend=False,
    ax=axes[0]
)

sns.lineplot(
    data=defunciones[defunciones["abrev_causa"].isin(causas_principales)],
    x="anio",
    y="cantidad_casos",
    hue="abrev_causa",
    estimator="sum",
    errorbar=None,
    linewidth=2.5,
    palette="tab10",
    ax=axes[0]
)

axes[0].set_title("a) Defunciones por causa (principales destacadas)")
axes[0].set_ylabel("Total de defunciones")

axes[0].legend(
    title="Causa",
    loc="upper center",
    bbox_to_anchor=(0.5, -0.2),
    ncol=4
)

## b) Resto de causas
causas_restantes = sorted(
    defunciones.loc[
        ~defunciones["abrev_causa"].isin(causas_principales),
        "abrev_causa"
    ].dropna().unique()
)

sns.lineplot(
    data=defunciones[~defunciones["abrev_causa"].isin(causas_principales)],
    x="anio",
    y="cantidad_casos",
    hue="abrev_causa",
    hue_order=causas_restantes,
    estimator="sum",
    errorbar=None,
    linewidth=2,
    ax=axes[1]
)

axes[1].set_title("b) Defunciones por causa (resto de causas)")
axes[1].set_xlabel("Año")
axes[1].set_ylabel("Total de defunciones")

axes[1].legend(
    title="Causa",
    loc="upper center",
    bbox_to_anchor=(0.5, -0.25),
    ncol=3
)

axes[1].set_xticks(sorted(defunciones["anio"].unique())) # Años enteros en eje x

plt.tight_layout()
plt.savefig("grafico_ii_defunciones_por_causa.jpg")

plt.show()
