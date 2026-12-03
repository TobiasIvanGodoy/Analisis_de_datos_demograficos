"""
INTEGRANTES DEL GRUPO: Tobías Godoy, Noelia Malisia y Celeste Pérez Ben
"""
"""
Código para generar el gráfico iii: Tasa de defunción por jurisdicción
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import duckdb as dd


# Cargar tablas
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

jurisdiccion = pd.read_csv(
    "jurisdiccion.csv",
    sep=",",
    encoding="utf-8"
)


# Gestinar causas de defunción para graficar (como en gráfico i):
# Abreviatura de causas. Para graficar se agrupa no por la letra del ID, sino por la descripción de la causa, ya que hay letras que pertenecen a categorías diferentes según el archivo compartido por los docentes.
# A su vez, las descripciones de las causas se abrevian y algunas categorías se unifican (i.e., del aparato circualtorio y sistema circulatorio)

defunciones["desc_causa"] = defunciones["desc_causa"].str.strip() # eliminar los espacios del principio y el final de los strings
defunciones["id_causa"] = defunciones["id_causa"].str.strip()

abreviaturas_causas = { # generar diccionario para poblar la tabla de defunciones.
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

# filtrar por 2022 y agrupar defunciones por provincia y tres causas: "Respiratorias", "COVID-19" y "Otras causas" (esta última agrupa todo el resto)

defunciones_filtrado = dd.query( 
    """SELECT
        id_jurisdiccion,
        abrev_causa,
        SUM(cantidad_casos) AS cantidad_defunciones
    FROM defunciones
    WHERE anio = 2022
    GROUP BY 
        id_jurisdiccion,
        abrev_causa        
        
     """).df()

defunciones_filtrado_causas = dd.query( 
    """SELECT
        id_jurisdiccion,
        CASE WHEN abrev_causa IN ('Respiratorias', 'COVID-19')
            THEN abrev_causa
        ELSE 'Otras causas'
        END AS abrev_causa_reclasificada,
        SUM(cantidad_defunciones) AS defunciones
    FROM defunciones_filtrado
    GROUP BY 
        id_jurisdiccion,
        abrev_causa_reclasificada
        
        
     """).df()

# tabla de habitantes por jurisdicción en 2022

habitantes_jurisdiccion = dd.query( 
    """SELECT
        id_jurisdiccion,
        SUM(valor) AS cantidad_habitantes
    FROM poblacion
    WHERE anio_censo = 2022
    GROUP BY id_jurisdiccion
        
     """).df()

    
# Join de tablas para calcular la tasa de defuncion cada 100000 habitantes por causa y jurisdicción
tasa_causa_jurisdiccion = dd.query( 
    """SELECT
        j.jurisdiccion,
        d.abrev_causa_reclasificada,
        SUM(d.defunciones) AS defunciones,
        h.cantidad_habitantes,
        SUM(d.defunciones) * 100000 / h.cantidad_habitantes AS tasa_100k
    FROM defunciones_filtrado_causas AS d
    JOIN habitantes_jurisdiccion AS h
        ON d.id_jurisdiccion = h.id_jurisdiccion
    JOIN jurisdiccion AS j
        ON d.id_jurisdiccion = j.id
    GROUP BY
        j.jurisdiccion,
        d.abrev_causa_reclasificada,
        h.cantidad_habitantes
        
        
     """).df()

# preparar parámetros para gráfico

df_apilado = tasa_causa_jurisdiccion.pivot_table(
    index="jurisdiccion",
    columns="abrev_causa_reclasificada",
    values="tasa_100k",
)

orden_jurisdicciones = (
    df_apilado.sum(axis=1)      
    .sort_values()              
    .index
)

df_apilado = df_apilado.loc[orden_jurisdicciones]

paleta_causas = {
    "COVID-19": "#4C9A2A",        
    "Respiratorias": "#4E79A7",   
    "Otras causas": "#B0B0B0"     
}

# gráfico de barras apiladas
sns.set_style("whitegrid")

plt.figure(figsize=(10, 6))

plt.bar(
    df_apilado.index,
    df_apilado["Otras causas"],
    label="Otras causas",
    color=paleta_causas["Otras causas"]
)

plt.bar(
    df_apilado.index,
    df_apilado["Respiratorias"],
    bottom=df_apilado["Otras causas"],
    label="Respiratorias",
    color=paleta_causas["Respiratorias"]
)

plt.bar(
    df_apilado.index,
    df_apilado["COVID-19"],
    bottom=df_apilado["Otras causas"] + df_apilado["Respiratorias"],
    label="COVID-19",
    color=paleta_causas["COVID-19"]
)

plt.xlabel("Jurisdicción")
plt.ylabel("Tasa de defunción cada 100.000 hab.")
plt.title("Tasa de defunción cada 100.000 habitantes por jurisdicción")

plt.xticks(rotation=45, ha="right")
plt.legend(title="Causa")

plt.tight_layout()
plt.savefig("grafico_iii_tasa_defuncion_jurisdiccion.jpg")
plt.show()