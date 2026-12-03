# -*- coding: utf-8 -*-
"""
Grupo: Data2

Integrantes: Noelia Soledad Malisia 111/25
             Tobias Ivan Godoy      374/25
             Celeste Pérez Ben      383/05
"""

ruta = "C:/Users/tobia/OneDrive/Facultad/Labo De Datos/TP 1/Tablas Originales/"

import pandas as pd
import duckdb as dd

#%%

defunciones = pd.read_csv(ruta + 'defunciones.csv')

categoriasDefunciones = pd.read_csv(ruta + 'categoriasDefunciones.csv')

#%%

df = dd.sql("""
            SELECT t1.anio, t1.jurisdiccion_de_residencia_id, t1.jurisdicion_residencia_nombre, UPPER(t1.cie10_causa_id) AS cie10_causa_id, t2.categorias AS cie10_clasificacion, t1.sexo_id, t1.sexo, t1.muerte_materna_id, t1.muerte_materna_clasificacion, t1.grupo_edad, t1.cantidad
            FROM defunciones AS t1
            LEFT OUTER JOIN categoriasDefunciones AS t2
            ON t1.cie10_causa_id = t2.codigo_def
            """).df()

defunciones = df
#%% marge de datos

defunciones['jurisdiccion_de_residencia_id'] = defunciones['jurisdiccion_de_residencia_id'].replace(98,99)

defunciones["Sexo"] = defunciones["Sexo"].replace("indeterminado", "desconocido")

defunciones["jurisdicion_residencia_nombre"] = defunciones["jurisdicion_residencia_nombre"].fillna('Sin Información')

defunciones['cie10_causa_id'] = defunciones['cie10_causa_id'].str.strip()

defunciones.loc[defunciones['grupo_edad'] == '01.De a 0  a 14 anios','grupo_edad'] = '01.De 0 a 14 anios'

#%%

defuncion_materna = dd.sql("""
                          SELECT DISTINCT anio, jurisdiccion_de_residencia_id AS id_jurisdiccion, cie10_causa_id AS id_causa, cie10_clasificacion AS desc_causa, muerte_materna_id AS tipo, grupo_edad, SUM(cantidad) AS cantidad_casos
                          FROM defunciones
                          WHERE muerte_materna_id IN ('T', 'M')
                          GROUP BY anio, id_causa, desc_causa, tipo, grupo_edad, jurisdiccion_de_residencia_id
                          ORDER BY anio DESC, cie10_causa_id ASC, grupo_edad ASC, cantidad_casos DESC;
                          """).df()
                          
defuncion_materna.to_csv("defuncion_materna.csv", index=False)
#%%
                         
defunciones_limpio = dd.sql("""
                     SELECT DISTINCT anio, jurisdiccion_de_residencia_id AS id_jurisdiccion, cie10_causa_id AS id_causa, cie10_clasificacion AS desc_causa, sexo, grupo_edad, SUM(cantidad) AS cantidad_casos
                     FROM defunciones
                     GROUP BY anio, id_causa, desc_causa, sexo, grupo_edad, id_jurisdiccion
                     ORDER BY anio ASC, grupo_edad ASC, sexo DESC;
                     """).df()
                     
defunciones_limpio.to_csv("defunciones_limpio.csv", index=False)  
         
#%%

defunciones_limpio = pd.read_csv(ruta + 'defunciones_limpio.csv')

defuncion_materna = pd.read_csv(ruta + 'defuncion_materna.csv')