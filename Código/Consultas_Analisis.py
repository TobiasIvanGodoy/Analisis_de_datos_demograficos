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

instituciones = pd.read_csv(carpeta + 'Instituciones.csv')
departamento = pd.read_csv(carpeta + 'departamento.csv')
jurisdiccion = pd.read_csv(carpeta + 'jurisdiccion.csv')
poblacion = pd.read_csv(carpeta + 'poblacion.csv', sep = ';')
defunciones = pd.read_csv(carpeta + 'defunciones_limpio.csv')

# %% Cobretura de Salud

consultaSQL = """
                SELECT DISTINCT  j.jurisdiccion, grupo_edad, sum(valor) AS privada_2010
                FROM poblacion AS p
                INNER JOIN jurisdiccion AS j
                ON j.id = id_jurisdiccion
                WHERE anio_censo = 2010 AND cobertura = 'no publica'
                GROUP BY grupo_edad, j.jurisdiccion, anio_censo, cobertura
              """
              
cobertura_salud_1 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT  j.jurisdiccion, grupo_edad, sum(valor) AS publica_2010
                FROM poblacion AS p
                INNER JOIN jurisdiccion AS j
                ON j.id = id_jurisdiccion
                WHERE anio_censo = 2010 AND cobertura = 'publica'
                GROUP BY grupo_edad, j.jurisdiccion, anio_censo, cobertura
              """
              
cobertura_salud_2 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT  j.jurisdiccion, grupo_edad, sum(valor) AS privada_2022
                FROM poblacion AS p
                INNER JOIN jurisdiccion AS j
                ON j.id = id_jurisdiccion
                WHERE anio_censo = 2022 AND cobertura = 'no publica'
                GROUP BY grupo_edad, j.jurisdiccion, anio_censo, cobertura
              """
              
cobertura_salud_3 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT  j.jurisdiccion, grupo_edad, sum(valor) AS publica_2022
                FROM poblacion AS p
                INNER JOIN jurisdiccion AS j
                ON j.id = id_jurisdiccion
                WHERE anio_censo = 2022 AND cobertura = 'publica'
                GROUP BY grupo_edad, j.jurisdiccion, anio_censo, cobertura
              """
              
cobertura_salud_4 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT cs1.jurisdiccion, cs1.grupo_edad, publica_2010, privada_2010
                FROM cobertura_salud_1 AS cs1
                INNER JOIN cobertura_salud_2 AS cs2
                ON cs1.jurisdiccion = cs2.jurisdiccion AND cs1.grupo_edad = cs2.grupo_edad
              """
              
cobertura_salud_2010 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT cs3.jurisdiccion, cs3.grupo_edad, publica_2022, privada_2022
                FROM cobertura_salud_3 AS cs3
                INNER JOIN cobertura_salud_4 AS cs4
                ON cs3.jurisdiccion = cs4.jurisdiccion AND cs3.grupo_edad = cs4.grupo_edad
              """
              
cobertura_salud_2022 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT cs2010.jurisdiccion, 
                        cs2010.grupo_edad, 
                        publica_2010 AS 'Habitantes sin cobertura en 2010', 
                        privada_2010 AS 'Habitantes con cobertura en 2010',
                        publica_2022 AS 'Habitantes sin cobertura en 2022',
                        privada_2022 AS 'Habitantes con cobertura en 2022'
                FROM cobertura_salud_2010 AS cs2010
                INNER JOIN cobertura_salud_2022 AS cs2022
                ON cs2010.jurisdiccion = cs2022.jurisdiccion AND cs2010.grupo_edad = cs2022.grupo_edad
                ORDER BY cs2010.jurisdiccion, cs2010.grupo_edad;
                """
              
cobertura_salud = dd.query(consultaSQL).df()

cobertura_salud.to_csv("cobertura_salud.csv", index = False)


# %% Establecimientos de salud con terapia intensiva

consultaSQL = """
                SELECT DISTINCT provincia_id, i.departamento_id, i.origen_financiamiento, count(*) As cantidad
                FROM instituciones AS i
                INNER JOIN departamento AS d
                ON i.departamento_id = d.id
                WHERE Internacion = 'SI'
                GROUP BY provincia_id, departamento_id, origen_financiamiento
              """

terapia_intensiva = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT j.jurisdiccion, ti.origen_financiamiento, sum(cantidad) AS cantidad
                FROM terapia_intensiva As ti
                INNER JOIN jurisdiccion AS j
                ON ti.provincia_id = j.id
                GROUP BY jurisdiccion, origen_financiamiento
                ORDER BY jurisdiccion, origen_financiamiento;
              """
              
terapia_intensiva = dd.query(consultaSQL).df()

terapia_intensiva.to_csv("terapia_intensiva.csv", index = False)

# %% Causas de muerte mas comunes

consultaSQL = """
                SELECT grupo_edad, Sexo, desc_causa AS categorias, sum(cantidad_casos) AS cant
                FROM defunciones 
                GROUP BY grupo_edad, Sexo, categorias
                ORDER BY grupo_edad, Sexo, cant DESC, categorias
              """

causas_muerte_mas_comunes = dd.query(consultaSQL).df()


consultaSQL = """
                SELECT *, 
                    row_number() OVER (PARTITION BY grupo_edad, Sexo ORDER BY cant DESC) AS ranking
                FROM causas_muerte_mas_comunes 
                GROUP BY grupo_edad, Sexo, categorias, cant

              """


causas_muerte_mas_comunes = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT grupo_edad, Sexo, categorias
                FROM causas_muerte_mas_comunes
                WHERE ranking <= 5
                GROUP BY grupo_edad, Sexo, categorias, ranking
                ORDER BY grupo_edad, Sexo, ranking, categorias
              """


causas_muerte_mas_comunes = dd.query(consultaSQL).df()

causas_muerte_mas_comunes.to_csv("causas_muerte_mas_comunes.csv", index = False)

# %% Causas de muerte menos comunes

consultaSQL = """
                SELECT grupo_edad, Sexo, desc_causa AS categorias, sum(cantidad_casos) AS cant
                FROM defunciones 
                GROUP BY grupo_edad, Sexo, categorias
                HAVING categorias <> 'None'
                ORDER BY grupo_edad, Sexo, cant DESC, categorias
              """

causas_muerte_menos_comunes = dd.query(consultaSQL).df()


consultaSQL = """
                SELECT *, 
                    row_number() OVER (PARTITION BY grupo_edad, Sexo ORDER BY cant ASC) AS ranking
                FROM causas_muerte_menos_comunes 
                GROUP BY grupo_edad, Sexo, categorias, cant

              """


causas_muerte_menos_comunes = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT grupo_edad, Sexo, categorias
                FROM causas_muerte_menos_comunes
                WHERE  ranking <= 5
                GROUP BY grupo_edad, Sexo, categorias, ranking
                ORDER BY grupo_edad, Sexo, ranking, categorias
              """


causas_muerte_menos_comunes = dd.query(consultaSQL).df()

causas_muerte_menos_comunes.to_csv("causas_muerte_menos_comunes.csv", index = False)
# %% Tasa de mortalidad por provincia

# Para calcular las tasas descarto los datos de Sexo desconocido y de edad sin especificar ya que no hay datos de poblacion para ellos

consultaSQL = """
                SELECT DISTINCT j.jurisdiccion, grupo_edad, Sexo, sum(cantidad_casos) AS muertes_cant
                FROM defunciones AS d
                INNER JOIN jurisdiccion AS j
                ON d.id_jurisdiccion = j.id
                WHERE anio = 2022 AND Sexo IN ('femenino', 'masculino') AND grupo_edad <> '06.Sin especificar'
                GROUP BY j.jurisdiccion, grupo_edad, Sexo,
                ORDER BY j.jurisdiccion, d.grupo_edad, d.sexo
              """

defunciones_provincia = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT  j.jurisdiccion, p.grupo_edad, p.sexo, sum(p.valor) AS poblacion_cant
                FROM poblacion AS p
                INNER JOIN jurisdiccion AS j
                ON p.id_jurisdiccion = j.id
                WHERE anio_censo = 2022
                GROUP BY j.jurisdiccion, grupo_edad, Sexo,
                ORDER BY j.jurisdiccion, p.grupo_edad, p.sexo
              """

poblacion_provincia = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT  pp.jurisdiccion, pp.grupo_edad, pp.sexo, (muertes_cant / poblacion_cant)*1000 AS 'Tasa de mortalidad'
                FROM defunciones_provincia AS dp
                INNER JOIN poblacion_provincia AS pp
                ON dp.jurisdiccion = pp.jurisdiccion AND dp.grupo_edad = pp.grupo_edad AND dp.sexo = pp.sexo
                ORDER BY pp.jurisdiccion, pp.grupo_edad, pp.sexo
              """

tasa_mortalidad = dd.query(consultaSQL).df()

tasa_mortalidad.to_csv("tasa_mortalidad.csv", index = False)

# %% Cambios en las causas de defuncion

consultaSQL = """
                SELECT DISTINCT desc_causa AS categoria,sum(cantidad_casos) AS cant
                FROM defunciones AS d
                WHERE anio = 2010
                GROUP BY categoria, anio
              """

causas_2010 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT desc_causa AS categoria,sum(cantidad_casos) AS cant
                FROM defunciones AS d
                WHERE anio = 2022
                GROUP BY categoria, anio
              """

causas_2022 = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT c2022.categoria, c2010.cant AS casos2010, c2022.cant AS casos2022
                FROM causas_2022 AS c2022
                LEFT OUTER JOIN causas_2010 AS c2010
                ON c2010.categoria = c2022.categoria
              """

cambios_causas = dd.query(consultaSQL).df()

consultaSQL = """
                SELECT categoria,(COALESCE(casos2022, 0) - COALESCE(casos2010, 0)) AS diferencia
                FROM cambios_causas
                ORDER BY diferencia DESC
              """

cambios_causas = dd.query(consultaSQL).df()

cambios_causas.to_csv("cambios_causas.csv", index = False)

