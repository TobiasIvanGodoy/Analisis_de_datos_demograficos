"""
Grupo: Data2

Integrantes: Noelia Soledad Malisia 111/25
             Tobias Ivan Godoy      374/25
             Celeste Pérez Ben      383/05
"""


import pandas as pd
import duckdb as dd
import io
import re

####### FX: CREAR DICCIONARIO DE AREAS Y DATOS ########

def diccionario_areas(anio,archivo):
        
    with open(archivo, 'r', encoding='latin-1') as f:
        lineas = f.readlines()
    
    areas_dict = {}
    
    area_actual = None
    contenido_area = []
    
    for linea in lineas:
        if 'RESUMEN' in linea:
          if area_actual and contenido_area:
              areas_dict[area_actual] = ''.join(contenido_area)
          break   # salir del loop, no procesar Resumen
          
        if 'AREA #' in linea:
            if area_actual and contenido_area:
                areas_dict[area_actual] = ''.join(contenido_area)
            
            partes = linea.split(';')
            numero = partes[1].replace('AREA #', '').strip()
            nombre = partes[2].strip()
            area_actual = f"{numero}_{nombre}_{anio}"
            contenido_area = [linea]
        else:
            if area_actual:
                contenido_area.append(linea)
    
    if area_actual and contenido_area:
        areas_dict[area_actual] = ''.join(contenido_area)

    return(areas_dict)




####### CREAR DATAFRAME PARA CADA CENSO ########
#### CENSO 2022
# archivo .csv original
archivo = "C:/Users/Celeste.Perez.Admin/Desktop/2026 Labo Datos/TP1/censo2022.csv"

diccionario_2022 =  diccionario_areas("2022", archivo)

filas = []

for area, texto in diccionario_2022.items():

    df = pd.read_csv(io.StringIO(texto), sep=";", header=None, dtype=str)

    df = df.fillna("").apply(lambda c: c.str.strip())

    cobertura = None

    for _, r in df.iterrows():

        # detectar cobertura
        if r[1] and r[1] not in ["Cobertura de salud", "Edad"]:
            cobertura = r[1]

        edad = r[2]

        # filas con edad válida
        if re.fullmatch(r"\d+|Total", edad):

            for sexo, col in {
                "Mujer/Femenino": 3,
                "Varón/Masculino": 4,
                "Total": 5
            }.items():

                valor = r[col]

                if valor in ["", "-", "nan"]:
                    continue

                filas.append({
                    "area": area,
                    "cobertura": cobertura,
                    "edad": edad,
                    "sexo": sexo,
                    "valor": int(valor.replace(" ", ""))
                })

censo2022 = pd.DataFrame(filas)
censo2022 = censo2022[  # borro las filas que contengan "Total"
    ~censo2022.apply(
        lambda fila: fila.astype(str).str.contains("Total", case=False, na=False).any(),
        axis=1
    )
]

censo2022["area"] = censo2022["area"].str.strip()   # quita los posibles espacios al principio y final del script para evitar problemas en los Join
censo2022["cobertura"] = censo2022["cobertura"].str.strip()
censo2022["edad"] = censo2022["edad"].str.strip()
censo2022["sexo"] = censo2022["sexo"].str.strip()


#### CENSO 2010
# archivo .csv original
archivo = "censo2010.csv"

diccionario_2010 =  diccionario_areas("2010", archivo)

filas = []

for area, texto in diccionario_2010.items():

    df = pd.read_csv(io.StringIO(texto), sep=";", header=None, dtype=str)

    df = df.fillna("").apply(lambda c: c.str.strip())

    cobertura = None

    for _, r in df.iterrows():

        if r[1] and r[1] not in ["Cobertura de salud", "Edad"]:
            cobertura = r[1]

        edad = r[2]

        # filas con edad válida
        if re.fullmatch(r"\d+|Total", edad):

            for sexo, col in {
                "Mujer": 4,
                "Varón": 3,
                "Total": 5
            }.items():

                valor = r[col]

                if valor in ["", "-", "nan"]:
                    continue

                filas.append({
                    "area": area,
                    "cobertura": cobertura,
                    "edad": edad,
                    "sexo": sexo,
                    "valor": int(valor.replace(" ", ""))
                })

censo2010 = pd.DataFrame(filas)
censo2010 = censo2010[  # borro las filas que contengan "Total"
    ~censo2010.apply(
        lambda fila: fila.astype(str).str.contains("Total", case=False, na=False).any(),
        axis=1
    )
]
censo2010["area"] = censo2010["area"].str.strip()   # quita los posibles espacios al principio y final del script para evitar problemas en los Join
censo2010["cobertura"] = censo2010["cobertura"].str.strip()
censo2010["edad"] = censo2010["edad"].str.strip()
censo2010["sexo"] = censo2010["sexo"].str.strip()


####### COMPATIBILIZAR DATAFRAMES ########
# cargar id_jurisdicciones segun tabla de defunciones para comparar con censo
id_jurisdicciones_defunciones = pd.read_csv(
    "id_jurisdiccion_defunciones.csv",
    sep=";",
    encoding="latin1"
)

id_jurisdicciones = dd.query(
    """SELECT DISTINCT jurisdiccion_de_residencia_id AS id_jurisdiccion, jurisdicion_residencia_nombre AS nombre
    FROM id_jurisdicciones_defunciones
    ORDER BY id_jurisdiccion;
            """).df()

id_jurisdicciones.to_csv("id_jurisdicciones.csv", sep=";", index=False, encoding="latin-1")            

# chequear que los id sean los mismos que en censos: OK
consultaSQL = """
               SELECT DISTINCT area
               FROM censo2010
               ORDER BY area
              """
areas_2010 = dd.query(consultaSQL).df() # jurisdicciones 2010 (mismo id que 2022)


#### CENSO 2010

# reclasificar cobertura
censo2010_coberturaOK = dd.query(
    """SELECT*,'2010' AS anio_censo,
    CASE WHEN cobertura IN (
            'Prepaga a través de obra social',
            'Obra social (incluye PAMI)',
            'Prepaga sólo por contratación voluntaria'
        ) THEN 'no publica'
        WHEN cobertura IN (
            'Programas o planes estatales de salud',
            'No tiene obra social, prepaga o plan estatal'
        ) THEN 'publica'
        ELSE cobertura
    END AS cobertura_reclasificada
FROM censo2010;
            """).df()
            
# cambiar a femenino/masculino
censo2010_cobertura_sexoOK = dd.query(
    """SELECT*,
    CASE WHEN sexo = 'Mujer'
        THEN 'femenino'
        WHEN sexo = 'Varón'
        THEN 'masculino'
    END AS sexo_reclasificado
FROM censo2010_coberturaOK;
            """).df()
            
# agregar id_jurisdiccion
censo2010_OK = dd.query(
    """SELECT *,
        CAST(regexp_extract(area, '^[0-9]{1,2}', 0)
            AS INTEGER
        ) AS id_jurisdiccion
    FROM censo2010_cobertura_sexoOK;
            """).df()



#### CENSO 2022

# areas mismo numero que 2010
consultaSQL = """
               SELECT DISTINCT area
               FROM censo2022
               ORDER BY area
              """
areas_2022 = dd.query(consultaSQL).df()


# reclasificar cobertura
censo2022_coberturaOK = dd.query(
    """SELECT*,'2022' AS anio_censo,
    CASE WHEN cobertura = 'Obra social o prepaga (incluye PAMI)'
        THEN 'no publica'
        WHEN cobertura IN (
            'No tiene obra social, prepaga ni plan estatal',
            'Programas o planes estatales de salud'
        ) THEN 'publica'
        ELSE cobertura
    END AS cobertura_reclasificada
FROM censo2022;
            """).df()
            
# cambiar a femenino/masculino
censo2022_cobertura_sexoOK = dd.query(
    """SELECT*,
    CASE WHEN sexo = 'Mujer/Femenino'
        THEN 'femenino'
        WHEN sexo = 'Varón/Masculino'
        THEN 'masculino'
    END AS sexo_reclasificado
FROM censo2022_coberturaOK;
            """).df()

# agregar id_jurisdiccion
censo2022_OK = dd.query(
    """SELECT *,
        CAST(regexp_extract(area, '^[0-9]{1,2}', 0)
            AS INTEGER
        ) AS id_jurisdiccion
    FROM censo2022_cobertura_sexoOK;
            """).df()
            
####### UNIR LOS DATAFRAMES DE LOS CENSOS ########
poblacion_edad = dd.query(  # sin agrupar con grupo_edad
    """SELECT
        anio_censo,
        id_jurisdiccion,
        edad,
        sexo_reclasificado AS sexo,
        cobertura_reclasificada AS cobertura,
        valor
    FROM censo2010_OK

    UNION ALL

    SELECT
        anio_censo,
        id_jurisdiccion,
        edad,
        sexo_reclasificado AS sexo,
        cobertura_reclasificada AS cobertura,
        valor
    FROM censo2022_OK;      

            """).df()

# usar grupo_edad de defunciones
defunciones = pd.read_csv(
    "defunciones.csv",
    sep=",",
    encoding="latin1"
)



grupo_edad_defunciones = dd.query(  
    """SELECT DISTINCT grupo_edad
    FROM defunciones
    ORDER BY grupo_edad;      

            """).df()
print(grupo_edad_defunciones)            


poblacion = dd.query(  # agrupar por grupo_edad
    """SELECT
        *,
        CASE
            WHEN edad ~ '^[0-9]+$' AND CAST(edad AS INTEGER) BETWEEN 0 AND 14
                THEN '01.De 0 a 14 anios'
            WHEN edad ~ '^[0-9]+$' AND CAST(edad AS INTEGER) BETWEEN 15 AND 34
                THEN '02.De 15 a 34 anios'
            WHEN edad ~ '^[0-9]+$' AND CAST(edad AS INTEGER) BETWEEN 35 AND 54
                THEN '03.De 35 a 54 anios'
            WHEN edad ~ '^[0-9]+$' AND CAST(edad AS INTEGER) BETWEEN 55 AND 74
                THEN '04.De 55 a 74 anios'
            WHEN edad ~ '^[0-9]+$' AND CAST(edad AS INTEGER) >= 75
                THEN '05.De 75 anios y mas'
            ELSE '06.Sin especificar'
        END AS grupo_edad
    FROM poblacion_edad;
    """).df()


poblacion.to_csv("poblacion.csv", sep=";", index=False, encoding="latin-1")
            
            


