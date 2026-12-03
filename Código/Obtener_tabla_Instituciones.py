# -*- coding: utf-8 -*-
"""
Grupo: Data2

Integrantes: Noelia Soledad Malisia 111/25
             Tobias Ivan Godoy      374/25
             Celeste Pérez Ben      383/05
"""

import pandas as pd
import duckdb as dd


carpeta = ""


instituciones = pd.read_excel(io = 'instituciones_de_salud.xlsx', sheet_name='Exportar Hoja de Trabajo', skiprows= 0)

# %%  Correccion de Datos 


instituciones = pd.DataFrame(instituciones).replace({'departamento_id' : { 0 : 1, 113 : 112, 58 : 658}})

instituciones.loc[instituciones['provincia_id'] == 50,'provincia_nombre'] = 'MENDOZA'
instituciones.loc[instituciones['provincia_id'] == 58,'provincia_nombre'] = 'NEUQUEN'
instituciones.loc[instituciones['provincia_id'] == 62,'provincia_nombre'] = 'RÍO NEGRO'
instituciones.loc[instituciones['provincia_id'] == 66,'provincia_nombre'] = 'SALTA'
instituciones.loc[(instituciones['provincia_nombre'] == 'CHACO') & (instituciones['provincia_id'] == 86),'departamento_nombre'] = 'INDEPENDENCIA'
instituciones.loc[(instituciones['provincia_nombre'] == 'CHACO') & (instituciones['provincia_id'] == 86),'provincia_id'] = 22

### Simplificacion de origen_fianciamiento
 
instituciones.loc[instituciones['origen_financiamiento'] == 'Provincial','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Municipal','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Nacional','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Universitario público','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Servicio Penitenciario Provincial','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Servicio Penitenciario Federal','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'FFAA/Seguridad','origen_financiamiento'] = 'Estatal'
instituciones.loc[instituciones['origen_financiamiento'] == 'Obra social','origen_financiamiento'] = 'Privado'
instituciones.loc[instituciones['origen_financiamiento'] == 'Mutual','origen_financiamiento'] = 'Privado'
instituciones.loc[instituciones['origen_financiamiento'] == 'Universitario privado','origen_financiamiento'] = 'Privado'
instituciones.loc[instituciones['origen_financiamiento'] == 'Otros','origen_financiamiento'] = 'Mixta'




# %% Creacion del indice de jurisdicciones


consultaSQL = """
                SELECT DISTINCT provincia_id AS id, provincia_nombre AS jurisdiccion
                FROM instituciones
                GROUP BY provincia_id, provincia_nombre,
                ORDER BY id;
              """
jurisdiccion = dd.query(consultaSQL).df()

jurisdiccion.to_csv("jurisdiccion.csv", index = False)

# %% Creacion del indice de departamentos


consultaSQL = """
                SELECT DISTINCT provincia_id, 
                        departamento_id AS id,  
                        departamento_nombre AS nombre,
                FROM instituciones
                GROUP BY provincia_id, departamento_id, nombre,
                ORDER BY provincia_id, id;
              """
departamento = dd.query(consultaSQL).df()

departamento.to_csv("departamento.csv", index = False)


# %% Creacion tabla Instituto limpia

consultaSQL = """
                SELECT establecimiento_id, departamento_id, departamento_nombre, origen_financiamiento, 
                    CASE WHEN tipologia_nombre IN ('Alto riesgo con terapia intensiva','Alto riesgo con terapia intensiva especializada')
                        THEN 'SI'
                        ELSE 'NO'
                    END AS Internacion
                FROM instituciones,
              """
institucionesFinal = dd.query(consultaSQL).df()

institucionesFinal.to_csv("Instituciones.csv", index = False)

