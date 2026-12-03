# -*- coding: utf-8 -*-
"""
Created on Sun Feb 15 20:41:00 2026

@author: tobia
"""

import pandas as pd
import duckdb as dd

defunciones = pd.read_csv("C:/Users/tobia/Downloads/defunciones.csv")


establecimientos = pd.read_excel("C:/Users/tobia/Downloads/instituciones_de_salud.xlsx")

#%% defunciones: 1 
    
métrica1 = dd.sql("""
                SELECT COUNT(*)
                FROM defunciones
                WHERE jurisdicion_residencia_nombre IS NULL;
                """).df()

métrica2 = dd.sql("""
                  SELECT COUNT(*)
                  FROM defunciones
                  """).df()        

resultado = 4996/825814

#%%defunciones: 2

métrica1 = dd.sql("""
                  SELECT COUNT(*)
                  FROM defunciones 
                  WHERE Sexo = 'indeterminado';
                  """).df()
                  
métrica2 = dd.sql("""
                  SELECT COUNT(*)
                  FROM defunciones 
                  WHERE sexo = 'desconocido';
                  """).df()

resultado = 221/ (221 + 5220)

#%%defunciones: 3

métrica1 = dd.sql("""
                  SELECT COUNT(t1.*)
                  FROM defunciones AS t1 
                  WHERE cie10_causa_id IN (
                      SELECT LOWER(t2.cie10_causa_id)
                      FROM defunciones AS t2);
                  """).df()
                  
resultado = 20

#%%defunciones: 4

métrica1 = dd.sql("""
                  SELECT COUNT(*)
                  FROM defunciones
                  WHERE muerte_materna_clasificacion IS NULL;
                  """).df()

resultado = 821551 / 825814

#%% defunciones: 5

métrica1 = dd.sql("""
                  SELECT sexo_id, COUNT(DISTINCT sexo)
                  FROM defunciones
                  GROUP BY sexo_id
                  ORDER BY sexo_id DESC;
                  """).df()

aux = dd.sql("""
             SELECT DISTINCT sexo_id
             FROM defunciones;
             """).df()
             
respuesta1 =  4/4
                   
métrica2 = dd.sql("""
                  SELECT jurisdiccion_de_residencia_id, COUNT(DISTINCT jurisdicion_residencia_nombre)
                  FROM defunciones
                  GROUP BY jurisdiccion_de_residencia_id
                  ORDER BY jurisdiccion_de_residencia_id DESC;
                  """).df()

aux2 = dd.sql("""
                  SELECT DISTINCT jurisdiccion_de_residencia_id
                  FROM defunciones;
              """).df()

respuesta2 = 26/26

#%% Establecimientos: 1

métrica1 = dd.sql("""
                  SELECT COUNT(*)
                  FROM establecimientos 
                  WHERE sitio_web IS NULL;
                  """).df()

respuesta = 33188/36011

#%%Establecimientos: 2

métrica1 = dd.sql("""
                  SELECT DISTINCT origen_financiamiento
                  FROM establecimientos;
                  """).df()
                  
respuesta = 13 -3 

#%%Establecimientos: 3

métrica1 = dd.sql("""
                  SELECT COUNT(*)
                  FROM establecimientos
                  WHERE codent IS NULL;
                  """).df()
                  
respuesta = 816/36011

#%%Establecimientos: 4

métrica1 = dd.sql("""
                  SELECT provincia_id
                  FROM establecimientos
                  GROUP BY provincia_id
                  HAVING COUNT(DISTINCT provincia_nombre) > 1;

                  """).df()
                  
respuesta = 5

#%%Establecimientos: 5

métrica1 = dd.sql("""
                  SELECT DISTINCT departamento_id, departamento_nombre
                  FROM establecimientos 
                  WHERE departamento_nombre = 'QUILMES';
                  """).df()
                  
respuesta = 2