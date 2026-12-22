# Glosario.

**cd601 · SQL para Ingeniería y Analítica de Datos** · Cloudevel® · 📘 Autoestudio

Este glosario reúne los términos técnicos de los notebooks de clase 01–09 y de los notebooks de autoestudio 00–09. Cada entrada ocupa cinco columnas: el término tal como aparece en el material, su nombre en inglés, su traducción al español entre paréntesis cuando aplica, y una definición breve para quien empieza.

Cuando el material usa el término en inglés, la columna «Término en el material» muestra ese término. La columna «Dónde se ve» indica los notebooks en los que aparece el término, ya sea con su nombre en inglés o en español: **C** son los notebooks de clase y **AE** los de autoestudio. Se calcula buscando cada término en cada notebook.

| Término en el material | Término en inglés | Traducción al español | Definición | Dónde se ve |
|---|---|---|---|---|
| **%%sql** | %%sql | — | Marca al inicio de una celda que indica que su contenido es *SQL* y se ejecuta como consulta. | C 01–09; AE 01–09 |
| **1:N** | one-to-many | (uno a muchos) | Relación en la que una fila de una tabla se relaciona con varias filas de otra, como una orden y sus artículos. | C 04; AE 00, 04, 09 |
| **3FN** | third normal form (3NF) | (tercera forma normal) | Forma normal en la que cada columna que no es clave depende de la clave de su tabla y no de otra columna no clave. | C 09 |
| **ACID** | ACID | — | Cuatro propiedades de las transacciones: atomicidad, consistencia, aislamiento y durabilidad. | AE 00, 08 |
| **acumulado** | running total | (total acumulado) | Suma que va agregando cada fila a las anteriores, calculada con `SUM(...) OVER (ORDER BY ...)`. | C 07; AE 06, 07 |
| **agregación** | aggregation | (agregación) | Resumir muchas filas en un solo valor, con funciones como `COUNT`, `SUM`, `AVG`, `MIN` o `MAX`. | C 03, 04, 07; AE 02–07, 09 |
| **agregación condicional** | conditional aggregation | (agregación condicional) | Agregación que usa `CASE` para sumar o contar sólo las filas que cumplen una condición. | C 04; AE 04 |
| **aislamiento** | isolation | (aislamiento) | Las transacciones que ocurren al mismo tiempo no se estorban: cada una ve los datos como si estuviera sola, en la medida que fije el nivel de aislamiento del motor. | AE 00 |
| **álgebra relacional** | relational algebra | (álgebra relacional) | Conjunto de operaciones que reciben relaciones, devuelven relaciones y pueden componerse. *SQL* se basa en ella; sus operaciones básicas son la selección, la proyección y el join. | C 01; AE 00–02, 04 |
| **alias** | alias | (alias) | Nombre alternativo que se da a una columna o a una tabla en el resultado, con `AS`. | C 02, 04; AE 01–09 |
| **almacenamiento** | storage | (almacenamiento) | Lugar y forma en que se guardan los datos. En varios *data warehouses* en la nube, el almacenamiento y el cómputo se separan. | C 09; AE 00 |
| **ALTER** | alter | (modificar) | Instrucción *DDL* que cambia la definición de un objeto que ya existe, por ejemplo `ALTER TABLE ... ADD COLUMN` para agregar una columna. | C 08; AE 08 |
| **Analítico** | analytical | (analítico) | Uso centrado en resumir muchos registros a la vez. Es lo que se llama *OLAP*. | C 01, 09; AE 00, 01, 09 |
| **AND, OR, NOT** | logical operators | (operadores lógicos) | Combinan condiciones: `AND` exige que se cumplan todas, `OR` que se cumpla alguna y `NOT` invierte la condición. `AND` se evalúa antes que `OR`. | C 02; AE 02 |
| **ANSI SQL** | ANSI SQL | (SQL estándar ANSI) | El estándar de *SQL*, publicado por primera vez en 1986. El taller se apega a él. | C 01; AE 01 |
| **ANY_VALUE** | any value | (cualquier valor) | Función de agregación que regresa uno de los valores del grupo, sin importar cuál. Sirve cuando se sabe que todos los valores del grupo son iguales o cuando basta con uno. | AE 03 |
| **Apache Iceberg** | Apache Iceberg | — | Formato de tabla abierto que se construye sobre archivos de datos, por lo general *Parquet* (también admite *ORC* y *Avro*), y se usa en arquitecturas *lakehouse*. | AE 00 |
| **arquitectura Inmon** | Inmon architecture | (arquitectura de Inmon) | Arquitectura de *data warehouse* que primero construye un EDW normalizado, en 3FN, y de él deriva los *data marts*. | C 09; AE 09 |
| **arquitectura Kimball** | Kimball architecture | (arquitectura de Kimball) | Arquitectura de *data warehouse* que modela de forma dimensional desde el inicio, con star schemas. | C 09; AE 09 |
| **AS** | as | (como) | Palabra que asigna un alias. | C 01–09; AE 01–09 |
| **assert** | assert | (afirmación / comprobación) | Instrucción de *Python* que verifica una condición y detiene la celda con un mensaje orientador si no se cumple; se usa en los notebooks de autoestudio para comprobar los ejercicios. | AE 01–09 |
| **atomicidad** | atomicity | (atomicidad) | La transacción ocurre completa o no ocurre: no se queda a la mitad. | AE 00, 08 |
| **ATTACH** | attach | (adjuntar) | Conecta otra base de datos para consultarla desde la base abierta, por ejemplo los datos del taller en sólo lectura. | C 08, 09; AE 08, 09 |
| **AVG** | avg | (promedio) | Calcula el promedio de los valores de una columna. | C 03, 05–08; AE 02, 03, 05–09 |
| **base de datos** | database | (base de datos) | Conjunto organizado de datos guardado en un sistema de almacenamiento, por ejemplo la base `thelook.duckdb` del taller. | C 01–07; AE 00–09 |
| **BEGIN** | begin transaction | (iniciar transacción) | Instrucción que inicia una transacción. En los notebooks se usa desde *Python* con `conexion.sql('BEGIN TRANSACTION')`, porque *JupySQL* rechaza `BEGIN` con el mensaje «JupySQL does not support transactions». | AE 08 |
| **BETWEEN** | between | (entre) | Comprueba si un valor está dentro de un rango, incluidos ambos extremos. | C 02, 05–08; AE 02, 05, 07 |
| **binder** | binder | (enlazador) | Etapa de *DuckDB* que resuelve los nombres y los tipos de la consulta: relaciona cada nombre con una columna o tabla real y comprueba que los tipos y las reglas de significado se cumplan. Un `Binder Error` indica que un nombre no se pudo resolver o que la consulta incumple una regla de significado (tipos incompatibles, columnas fuera de `GROUP BY`, agregaciones o window functions en `WHERE`). | C 03; AE 01–07 |
| **campos anidados** | nested fields | (campos anidados) | Columnas que contienen una lista de registros dentro de una sola fila, por ejemplo una orden con sus artículos. Es otra forma de denormalizar. | C 09 |
| **Carga incremental** | incremental load | (carga incremental) | Actualizar una tabla procesando sólo los registros nuevos o modificados, por ejemplo con `MERGE`. | C 08, 09; AE 08, 09 |
| **CASCADE** | cascade | (en cascada) | Al eliminar un objeto, elimina también los objetos que dependen de él; por ejemplo, `DROP SCHEMA ... CASCADE` elimina el schema junto con sus tablas y views. | C 08, 09; AE 08, 09 |
| **CASE** | case | (caso) | Evalúa condiciones en orden y regresa el valor de la primera que se cumple; `ELSE` define el valor por omisión. | C 01, 03–05; AE 03–05, 09 |
| **CAST** | cast | (convertir) | Convierte un valor de un tipo de dato a otro: `CAST(expresión AS tipo)`. | C 01, 05, 07; AE 05–09 |
| **catálogo** | catalog | (catálogo) | Primer nivel del nombre completo de una tabla (`catálogo.esquema.tabla`). Es la base de datos o el conjunto de bases que contiene los schemas. | C 08; AE 01, 08 |
| **CHECK** | check constraint | (restricción de verificación) | Restricción que exige que los valores de una columna cumplan una condición, por ejemplo `CHECK (mes BETWEEN 1 AND 12)`. | C 08; AE 08 |
| **cláusula** | clause | (cláusula) | Cada parte de una consulta, como `SELECT`, `FROM`, `WHERE`, `GROUP BY` o `ORDER BY`. | C 01–03, 05, 07; AE 01–03, 05, 07 |
| **clave** | key | (clave) | Columna, o conjunto de columnas, que identifica una fila o que relaciona tablas. | C 01, 04, 08, 09; AE 00–02, 04, 08 |
| **clave compuesta** | composite key | (clave compuesta) | Clave formada por dos o más columnas juntas, por ejemplo `PRIMARY KEY (anio, mes, categoria)`. | AE 08 |
| **Clave-valor** | key-value store | (almacén clave-valor) | Sistema que guarda pares «clave → valor», como un diccionario enorme, y lee o escribe muy rápido un dato cuando se conoce su clave. Ejemplos: *Redis*, *Valkey*, *Amazon DynamoDB*, *etcd*. | AE 00 |
| **COALESCE** | coalesce | (el primero no nulo) | Regresa el primer valor que no es `NULL` de su lista. | C 01, 02; AE 02 |
| **columna** | column | (columna) | Cada uno de los campos de una tabla. Tiene un nombre y un tipo de dato, y contiene un valor en cada fila. | C 01–09; AE 00–09 |
| **Columnar** | columnar database | (base de datos columnar) | Sistema que guarda juntos los valores de cada columna, separados de las demás columnas. Así, una consulta que usa pocas columnas de muchísimas filas lee sólo esas columnas. Ejemplos: *DuckDB*, *ClickHouse*, y los *data warehouses* en la nube. | C 09; AE 00, 02, 09 |
| **columnas anchas** | wide-column database | (base de datos de columnas anchas) | Sistema que agrupa columnas en familias y está pensado para escrituras masivas distribuidas, como *Apache Cassandra* o *Apache HBase*. Comparte la palabra «columnar» con las bases columnares analíticas, pero resuelve otro problema. | AE 00 |
| **columnas calculadas** | calculated columns | (columnas calculadas) | Columnas nuevas que se obtienen operando sobre otras columnas, por ejemplo `retail_price - cost`. | C 02; AE 01, 02 |
| **comentario** | comment | (comentario) | Texto que el motor ignora, escrito después de `--`. | AE 01 |
| **comillas** | quotes | (comillas) | Las cadenas de texto se escriben con comillas simples; las comillas dobles delimitan identificadores, como un alias con espacios. | C 01, 02, 05; AE 01, 02, 04, 09 |
| **COMMIT** | commit | (confirmar) | Instrucción que confirma una transacción y hace permanentes sus cambios. | AE 08 |
| **cómputo** | compute | (cómputo) | Procesamiento de las consultas. En varios *data warehouses* en la nube puede aumentarse sin copiar los datos. | C 09 |
| **consistencia** | consistency | (consistencia) | La transacción lleva la base de datos de un estado válido a otro estado válido, respetando sus reglas. | AE 00 |
| **consulta** | query | (consulta) | Pregunta que se hace a la base de datos para obtener datos, escrita normalmente con `SELECT`. | C 01–09; AE 00–09 |
| **conteo condicional** | conditional count | (conteo condicional) | Contar sólo las filas que cumplen una condición, con `COUNT(CASE WHEN ... THEN 1 END)` o con `FILTER`. | C 03; AE 03, 04 |
| **COUNT** | count | (contar) | Cuenta filas (`COUNT(*)`), valores no nulos (`COUNT(columna)`) o valores distintos (`COUNT(DISTINCT columna)`). | C 03–05, 08, 09; AE 02–09 |
| **COUNTIF** | count if | (contar si) | Función de *BigQuery* que cuenta las filas que cumplen una condición. En *DuckDB* se escribe `COUNT(*) FILTER (WHERE condición)` o `COUNT_IF(condición)` (también `countif`). | C 03; AE 03 |
| **CREATE OR REPLACE** | create or replace | (crear o reemplazar) | Crea un objeto y, si ya existe, lo reemplaza. No es estándar. | C 08, 09; AE 08, 09 |
| **CREATE SCHEMA** | create schema | (crear esquema) | Crea un schema. | C 08, 09; AE 08, 09 |
| **CREATE TABLE** | create table | (crear tabla) | Crea una tabla definiendo sus columnas, tipos y restricciones. | C 01, 08, 09; AE 07–09 |
| **CREATE TABLE ... AS** | create table as select (CTAS) | (crear tabla a partir de una consulta) | Crea una tabla con el resultado de una consulta; la tabla toma su estructura de ese resultado. Es la forma más común de materializar una transformación. | C 01, 08; AE 08, 09 |
| **CREATE VIEW** | create view | (crear vista) | Guarda una consulta con nombre como view. | C 08; AE 08 |
| **CROSS JOIN** | cross join | (producto cartesiano) | Regresa todas las combinaciones posibles entre las filas de dos tablas. | C 04; AE 04 |
| **CSV** | comma-separated values (CSV) | (valores separados por comas) | Formato de archivo de texto en el que cada línea es una fila y los valores se separan con comas. | C 01; AE 00 |
| **CTE** | common table expression (CTE) | (expresión de tabla común) | Resultado intermedio con nombre, definido con `WITH`, que se usa como si fuera una tabla. Permite escribir transformaciones como pasos legibles. | C 06, 07; AE 06, 07, 09 |
| **CURRENT ROW** | current row | (fila actual) | Límite del marco de una window: la fila que se está calculando. | C 07; AE 07 |
| **data lake** | data lake | (lago de datos) | Almacenamiento de archivos en su formato original (*CSV*, *JSON*, *Parquet*, imágenes, registros de eventos), casi siempre en un almacenamiento de objetos, para guardar a bajo costo grandes volúmenes de datos crudos. | AE 00 |
| **data marts** | data mart | (mercado de datos) | Subconjunto de un *data warehouse* orientado a un área o proceso de negocio, por ejemplo sólo ventas o sólo inventario. | C 09; AE 09 |
| **data warehouse** | data warehouse | (almacén de datos) | Base de datos preparada para analítica, alimentada desde los sistemas *OLTP*, que integra datos de muchos sistemas para responder preguntas de negocio sobre el historial completo. Ejemplos: *BigQuery*, *Snowflake*, *Amazon Redshift*. | C 01, 09; AE 00, 09 |
| **dataset** | dataset | (conjunto de datos) | Colección de datos. En *BigQuery*, así se llama un schema. También se usa para el conjunto de datos público *TheLook eCommerce*. | C 01, 08; AE 08 |
| **DATE** | date | (fecha) | Tipo de dato para una fecha de calendario, por ejemplo `DATE '2024-03-15'`. | C 01, 05, 07; AE 05–09 |
| **DATE_DIFF** | date_diff | (diferencia de fechas) | Función de *DuckDB* que calcula la diferencia entre dos fechas o momentos en la unidad indicada. Otros motores usan `TIMESTAMP_DIFF` o `DATEDIFF`. | C 05; AE 05 |
| **DATE_TRUNC** | date_trunc | (truncar fecha) | Lleva una fecha al inicio de su periodo, por ejemplo al inicio del mes. Su sintaxis varía entre motores. | C 05; AE 05 |
| **DATETIME** | datetime | (fecha y hora) | Tipo de dato de fecha y hora sin zona horaria en algunos motores, como *BigQuery*. En *DuckDB*, `DATETIME` es un alias de `TIMESTAMP`. | C 05; AE 05 |
| **DDL** | Data Definition Language (DDL) | (lenguaje de definición de datos) | Parte de *SQL* que crea, modifica y elimina objetos: `CREATE`, `ALTER`, `DROP`. | C 08; AE 08 |
| **De documentos** | document database | (base de datos de documentos) | Sistema que guarda cada registro como un documento, por lo general en formato *JSON*, con su propia estructura. Sirve cuando la forma de los datos cambia de un registro a otro. Ejemplos: *MongoDB*, *Couchbase*, *Firestore*. | AE 00 |
| **De grafos** | graph database | (base de datos de grafos) | Sistema que guarda nodos (entidades) y aristas (relaciones entre ellas), y responde preguntas sobre conexiones y caminos, como detectar fraude. Ejemplos: *Neo4j*, *Amazon Neptune*, *JanusGraph*. | AE 00 |
| **De series de tiempo** | time series database | (base de datos de series de tiempo) | Sistema que guarda mediciones ordenadas por el momento en que ocurrieron y responde consultas por intervalos de tiempo, como lecturas de sensores. Ejemplos: *InfluxDB*, *TimescaleDB*, *Prometheus*. | AE 00 |
| **DECIMAL** | decimal | (número decimal exacto) | Tipo de dato para números con decimales exactos, por ejemplo `DECIMAL(10,2)`: 10 dígitos en total, 2 de ellos decimales. | C 08; AE 00, 02, 08 |
| **declarativo** | declarative | (declarativo) | Se dice de un lenguaje en el que se describe qué resultado se quiere, no los pasos para obtenerlo. | C 01; AE 00, 01 |
| **deduplicación** | deduplication | (deduplicación) | Quedarse con una sola fila por entidad cuando hay varias versiones del mismo registro, numerando con `ROW_NUMBER()` y conservando la fila 1. | C 07; AE 07, 08 |
| **DEFAULT** | default | (valor por omisión) | Valor que toma una columna cuando no se indica otro. `SET DEFAULT` es también una acción posible de una foreign key. | AE 08 |
| **DELETE** | delete | (eliminar) | Elimina filas de una tabla. Sin `WHERE`, elimina todas las filas. | C 08; AE 07, 08 |
| **Delta Lake** | Delta Lake | — | Formato de tabla abierto que se construye sobre archivos *Parquet* y se usa en arquitecturas *lakehouse*. | AE 00 |
| **denormalización** | denormalization | (denormalización) | Combinar de antemano las tablas relacionadas en una estructura preparada para consultarse, aunque eso implique repetir datos. | C 08, 09; AE 08, 09 |
| **DENSE_RANK** | dense_rank | (rango denso) | Asigna posiciones; las filas empatadas reciben el mismo número y el siguiente no se salta: 1, 2, 2, 3. | C 07; AE 07 |
| **desempate** | tie-breaker | (desempate) | Columna adicional en `ORDER BY` que decide el orden cuando hay empate, para que el resultado sea reproducible. | C 07; AE 02, 07 |
| **devcontainer** | development container | (contenedor de desarrollo) | Entorno de trabajo preparado con todas las herramientas del taller, que puede abrirse en *GitHub Codespaces* o localmente. | C 01 |
| **dialecto** | dialect | (dialecto) | Variante de *SQL* de un motor, con sus extensiones y diferencias respecto al estándar, como *GoogleSQL* en *BigQuery* o *T-SQL* en *SQL Server*. | C 01–08; AE 01–08 |
| **dimensional** | dimensional modeling | (modelado dimensional) | Forma de modelar para analítica con tablas de hechos y dimensiones, como en la arquitectura de Kimball. | C 09 |
| **dimensiones** | dimension | (dimensión) | En un star schema, las tablas que describen el contexto de los hechos, como cliente, producto o fecha. | C 09; AE 09 |
| **DISTINCT** | distinct | (distinto) | Elimina filas repetidas del resultado. | C 01–03, 06, 09; AE 01–03, 06, 08, 09 |
| **DML** | Data Manipulation Language (DML) | (lenguaje de manipulación de datos) | Parte de *SQL* que inserta, modifica y elimina filas: `INSERT`, `UPDATE`, `DELETE`, `MERGE`. | C 01, 08; AE 08 |
| **DQL** | Data Query Language (DQL) | (lenguaje de consulta de datos) | Parte de *SQL* que consulta datos; su instrucción central es `SELECT`. | C 02; AE 08 |
| **DROP** | drop | (eliminar) | Elimina un objeto completo (tabla, view o schema) con su estructura y sus datos. | C 08, 09; AE 08, 09 |
| **DuckDB** | DuckDB | — | Motor de bases de datos analítico que se ejecuta dentro del propio proceso, sin servidor, guarda una base completa en un solo archivo y almacena los datos por columnas. Es el motor del taller. | C 01–09; AE 00–09 |
| **duplicación de filas** | row duplication | (duplicación de filas) | Cuando una fila coincide con varias de la otra tabla en un join, se repite, y las sumas de sus columnas se inflan. | C 04; AE 04, 09 |
| **durabilidad** | durability | (durabilidad) | Una vez confirmada una transacción, sus cambios no se pierden, aunque falle el sistema. | AE 00 |
| **EDW** | enterprise data warehouse (EDW) | (almacén de datos empresarial) | En la arquitectura de Inmon, el *data warehouse* central y normalizado (en 3FN) del que se derivan los *data marts*. | C 09 |
| **ELT** | Extract, Load, Transform (ELT) | (extraer, cargar y transformar) | Forma de integrar datos en la que primero se cargan y después se transforman dentro de la base, por ejemplo con `CREATE TABLE ... AS`. | C 08; AE 08 |
| **EXCEPT** | except | (diferencia) | Operador de conjuntos que regresa las filas de la primera consulta que no aparecen en la segunda. | C 06; AE 06 |
| **EXISTS** | exists | (existe) | Regresa verdadero si la subconsulta encuentra al menos una fila. | C 06, 08, 09; AE 06, 08, 09 |
| **EXTRACT** | extract | (extraer) | Obtiene una parte de una fecha o de un intervalo: `EXTRACT(parte FROM fecha)`. | C 01, 05–08; AE 05–08 |
| **FETCH FIRST** | fetch first | (obtener las primeras) | Forma estándar de regresar sólo las primeras n filas: `FETCH FIRST n ROWS ONLY`. | C 01–09; AE 01–07, 09 |
| **fila** | row | (fila) | Cada uno de los registros de una tabla. Qué representa una fila es la granularidad de la tabla. | C 01–09; AE 00–09 |
| **FILTER** | filter | (filtrar) | Cláusula estándar que aplica una agregación sólo a las filas que cumplen una condición: `COUNT(*) FILTER (WHERE ...)`. | C 03; AE 03 |
| **foreign key** | foreign key | (clave foránea) | Columna que apunta normalmente a la primary key de otra tabla (también puede apuntar a una columna `UNIQUE` o a la misma tabla), por ejemplo `orders.user_id` → `users.id`. Así se relacionan las tablas. | C 04; AE 00, 04, 08 |
| **formato de archivo** | file format | (formato de archivo) | Forma en que se escriben los datos dentro de un archivo, como *CSV*, *JSON* o *Parquet*. | AE 00 |
| **formato de tabla** | table format | (formato de tabla) | Capa que se construye sobre archivos como *Parquet* y añade la estructura de una tabla, transacciones y control de versiones, como *Delta Lake* o *Apache Iceberg*. Es lo que permite un *lakehouse*. | AE 00 |
| **fotografía** | snapshot | (fotografía) | Copia de los datos tal como estaban en un momento. Una tabla denormalizada es una fotografía: no refleja los cambios posteriores en las tablas de origen. No confundir con el aislamiento de **instantánea** (*snapshot isolation*), que es un nivel de aislamiento de las transacciones. | C 09; AE 09 |
| **FROM** | from | (desde) | Cláusula que indica de qué tabla se leen los datos. | C 01–09; AE 01–09 |
| **FULL OUTER JOIN** | full outer join | (combinación externa completa) | Conserva todas las filas de ambas tablas, con `NULL` donde no hay coincidencia. Sirve para conciliar dos fuentes. | C 04; AE 04 |
| **función de agregación** | aggregate function | (función de agregación) | Función que resume varias filas en un solo valor. Ignora los `NULL`, excepto `COUNT(*)`. | C 03; AE 03, 07 |
| **funciones de desplazamiento** | offset functions | (funciones de desplazamiento) | Window functions que traen el valor de otra fila, como `LAG` y `LEAD`. | C 07; AE 07 |
| **Granularidad** | granularity | (granularidad) | Qué representa una fila de una tabla. Antes de hacer un join o de denormalizar, se identifica la granularidad de cada tabla. | C 04, 09; AE 00, 04, 08, 09 |
| **GROUP BY** | group by | (agrupar por) | Divide las filas en grupos y calcula las agregaciones para cada uno. Toda columna en `SELECT` debe estar en `GROUP BY` o dentro de una función de agregación. | C 01–09; AE 02–09 |
| **HAVING** | having | (teniendo) | Filtra grupos después de agregar, a diferencia de `WHERE`, que filtra filas antes de agrupar. | C 03, 07; AE 02–04, 07 |
| **IF EXISTS** | if exists | (si existe) | Evita el error cuando el objeto no existe. No es estándar, pero lo admiten casi todos los motores. | C 08, 09; AE 08, 09 |
| **ILIKE** | ilike | (like sin distinguir mayúsculas) | Versión de `LIKE` que no distingue mayúsculas de minúsculas; es una extensión de algunos motores. | C 02; AE 02 |
| **IN** | in | (en) | Comprueba si un valor pertenece a una lista o al resultado de una subconsulta. | C 02–05; AE 02, 04–08 |
| **índice** | index | (índice) | Estructura auxiliar que permite encontrar filas rápido sin recorrer toda la tabla. *DuckDB* crea un índice para cada `PRIMARY KEY`. | AE 08 |
| **INFORMATION_SCHEMA** | information schema | (esquema de información) | Schema estándar con views que describen los objetos de la base de datos, como `information_schema.tables` e `information_schema.columns`. | C 01; AE 01, 02, 08 |
| **INNER JOIN** | inner join | (combinación interna) | Regresa sólo las filas que tienen coincidencia en ambas tablas. `JOIN` sin calificativo equivale a `INNER JOIN`. | C 04, 09; AE 04, 09 |
| **INSERT** | insert | (insertar) | Agrega filas a una tabla, con valores o con el resultado de una consulta. | C 08; AE 07, 08 |
| **instantánea** | snapshot isolation | (aislamiento de instantánea) | Nivel de aislamiento en el que cada transacción ve los datos tal como estaban al comenzar. No confundir con la **fotografía** (*snapshot*) de una tabla denormalizada, que es una copia de los datos en un momento. | AE 00 |
| **INTEGER** | integer | (número entero) | Tipo de dato para números sin decimales. | C 08; AE 00, 01, 08 |
| **INTERSECT** | intersect | (intersección) | Operador de conjuntos que regresa las filas que aparecen en los resultados de las dos consultas. | C 06; AE 06 |
| **INTERVAL** | interval | (intervalo) | Tipo de dato para una duración, por ejemplo `INTERVAL '7' DAY`. | C 05; AE 05 |
| **ISO 8601** | ISO 8601 | — | Formato internacional de fechas y horas (año-mes-día), usado en los literales de fecha. | C 05; AE 05 |
| **join** | join | (combinación) | Operación que forma filas a partir de dos tablas, según una condición. En *SQL* se escribe con `JOIN`. | C 01, 04–09; AE 01, 03–09 |
| **JSON** | JavaScript Object Notation (JSON) | — | Formato de texto para datos con estructura, usado por las bases de documentos y por muchas bases relacionales que también guardan documentos. | C 01; AE 00 |
| **JupySQL** | JupySQL | — | Extensión de *Jupyter* que permite escribir *SQL* directamente en las celdas, con `%%sql`. Trabaja en *autocommit*: confirma cada instrucción por separado, rechaza `BEGIN` y, si se ejecuta una celda `%%sql` mientras hay una transacción abierta desde *Python*, la confirma. | C 01; AE 01–09 |
| **Jupyter** | Jupyter | — | Entorno de notebooks en el que se ejecutan los notebooks del taller. | C 01; AE 01 |
| **kernel** | kernel | (núcleo) | Proceso que ejecuta las celdas de un notebook. | C 08, 09; AE 08, 09 |
| **LAG** | lag | (anterior) | Obtiene el valor de una fila anterior dentro de la misma partición, según el orden de `ORDER BY`; no usa el marco de la window. | C 01, 07; AE 07 |
| **lakehouse** | lakehouse | (arquitectura lakehouse) | Arquitectura que da a los archivos del *data lake* capacidades de *data warehouse* (tablas con schema, transacciones *ACID*, historial) mediante formatos de tabla abiertos como *Delta Lake* o *Apache Iceberg*. | AE 00 |
| **LEAD** | lead | (siguiente) | Obtiene el valor de una fila posterior dentro de la misma partición, según el orden de `ORDER BY`; no usa el marco de la window. | C 01, 07; AE 07 |
| **LEFT JOIN** | left join | (combinación izquierda) | Conserva todas las filas de la tabla de la izquierda; cuando no hay coincidencia, las columnas de la derecha quedan en `NULL`. | C 04, 09; AE 04, 09 |
| **LIKE** | like | (como, parecido a) | Comprueba si un texto coincide con un patrón; `%` representa cualquier secuencia de caracteres. | C 02; AE 02 |
| **LIMIT** | limit | (límite) | Forma no estándar, pero muy difundida, de limitar el número de filas del resultado. *BigQuery*, *MySQL* y *SQLite* sólo admiten `LIMIT`. | C 02; AE 02 |
| **literal** | literal | (literal) | Valor escrito directamente en la consulta, como `42`, `'Jeans'` o `DATE '2024-03-15'`. | C 01, 05; AE 01, 05 |
| **lote de cambios** | batch | (lote) | Conjunto de registros nuevos y modificados que llega para actualizar una tabla, normalmente guardado en un área de staging. | C 08; AE 07, 08 |
| **LOWER** | lower | (minúsculas) | Convierte un texto a minúsculas, por ejemplo para comparar sin distinguir mayúsculas: `LOWER(name) LIKE '%denim%'`. | C 02; AE 02 |
| **marco** | window frame | (marco de la ventana) | Filas de la window que se consideran en el cálculo, indicadas con `ROWS BETWEEN`. | C 07; AE 07 |
| **materializar** | materialize | (materializar) | Guardar el resultado de una consulta como una tabla. | C 08, 09; AE 08, 09 |
| **MAX** | max | (máximo) | Regresa el valor más grande de una columna. | C 03; AE 03, 05, 08 |
| **medida** | measure | (medida) | Valor numérico que se puede sumar o promediar para analizar un hecho, como el precio o la cantidad de cada artículo vendido. En un star schema, las medidas viven en la tabla de hechos. | C 09; AE 09 |
| **MERGE** | merge | (fusionar) | Actualiza las filas existentes e inserta las nuevas en una sola operación; es el patrón de carga incremental. | C 01, 08, 09; AE 07–09 |
| **MIN** | min | (mínimo) | Regresa el valor más pequeño de una columna. | C 03; AE 03, 08 |
| **MOD** | modulo | (módulo) | Operador (`a % b`) o función (`MOD(a, b)`) que regresa el residuo de una división entera. `MOD(id, 50) = 0` es verdadero cuando `id` es múltiplo de 50. | C 08; AE 08 |
| **modelo relacional** | relational model | (modelo relacional) | Forma de organizar datos en relaciones (tablas) con filas y columnas, independiente de cómo se almacenan en la máquina. Lo propuso *E. F. Codd* en 1970. | C 01; AE 00, 01 |
| **motor** | engine | (motor de base de datos) | Programa que guarda los datos y ejecuta las consultas, como *DuckDB*, *PostgreSQL* o *Spark*. | C 01–09; AE 00–09 |
| **multiconjuntos** | multiset | (multiconjunto) | Colección que, a diferencia de un conjunto, admite elementos repetidos. En *SQL*, las tablas y los resultados son multiconjuntos: pueden tener filas repetidas, a menos que se use `DISTINCT`. | C 01 |
| **N:1** | many-to-one | (muchos a uno) | La misma relación vista desde el otro lado: cada fila de una tabla coincide con a lo sumo una fila de la otra. Un join N:1 no duplica filas. | C 09; AE 00, 04, 09 |
| **nivel de aislamiento** | isolation level | (nivel de aislamiento) | Grado de rigor con que un motor aísla las transacciones simultáneas. El nivel más estricto, serializable, no siempre es el que se usa por omisión; *DuckDB* usa aislamiento de instantánea. | AE 00 |
| **normalización** | normalization | (normalización) | Diseño en el que cada entidad se guarda en su propia tabla y cada dato existe en un solo lugar, para evitar datos repetidos y anomalías al modificar (por ejemplo, cambiar un dato en una fila y olvidarlo en otra). | C 04, 09; AE 04, 09 |
| **NOT ENFORCED** | not enforced | (no aplicada) | Aviso de que una restricción se declara pero el motor no la verifica. En *BigQuery*, `PRIMARY KEY` y `FOREIGN KEY` son sólo informativas (`NOT ENFORCED`). | AE 08 |
| **NOT NULL** | not null | (no nulo) | Restricción que impide que una columna quede sin valor. | C 02, 05–08; AE 02, 05–08 |
| **notebook** | notebook | (cuaderno) | Documento que combina texto explicativo y celdas de código que se ejecutan. | C 01–09; AE 00–09 |
| **NULL** | null | (nulo) | Ausencia de valor. No es igual a cero ni a un texto vacío, y no se compara con `=`: se usa `IS NULL` o `IS NOT NULL`. | C 01–09; AE 01–09 |
| **NULLIF** | nullif | (nulo si) | Regresa `NULL` si sus dos argumentos son iguales. `NULLIF(divisor, 0)` evita la división entre cero. | C 01, 03, 07, 09; AE 03, 04, 07, 09 |
| **OFFSET** | offset | (desplazamiento) | Indica cuántas filas saltar antes de empezar a regresar resultados. | C 02 |
| **OLAP** | Online Analytical Processing (OLAP) | (procesamiento analítico en línea) | Uso de los datos centrado en consultar y resumir muchas filas a la vez, como ventas por mes, por producto o por país: se lee mucho y se escribe poco. | C 01, 09; AE 00, 01, 09 |
| **OLTP** | Online Transaction Processing (OLTP) | (procesamiento de transacciones en línea) | Uso de los datos centrado en registrar operaciones del día a día, como una compra o un alta de cliente: se escriben y se leen pocas filas cada vez. | C 01, 04, 09; AE 00, 01, 09 |
| **ON** | on | (sobre) | Indica la condición del join, que casi siempre iguala una clave con la foreign key correspondiente. | C 04–09; AE 04–09 |
| **ON CONFLICT** | on conflict | (en caso de conflicto) | Extensión de algunos motores, como *SQLite*, que indica qué hacer cuando una inserción choca con una clave existente; se usa para hacer *upsert*. | C 08; AE 08 |
| **ON DELETE CASCADE** | on delete cascade | (en cascada al borrar) | Acción de una foreign key que, al borrar una fila, borra también las filas de otras tablas que apuntan a ella. *DuckDB* no la admite. | AE 08 |
| **operadores de comparación** | comparison operators | (operadores de comparación) | `=`, `<>`, `<`, `<=`, `>` y `>=`: comparan valores en una condición. | C 02; AE 02 |
| **operadores de conjuntos** | set operators | (operadores de conjuntos) | Apilan los resultados de dos consultas con las mismas columnas: `UNION ALL`, `UNION DISTINCT`, `INTERSECT`, `EXCEPT`. | C 06; AE 06 |
| **orden lógico de ejecución** | logical order of execution | (orden lógico de ejecución) | Orden en que el motor evalúa las cláusulas, distinto del orden en que se escriben: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `FETCH FIRST`. | C 02, 03; AE 02, 03 |
| **ORDER BY** | order by | (ordenar por) | Cláusula que ordena el resultado. `ASC` ordena de menor a mayor y `DESC` de mayor a menor. Sin `ORDER BY`, el orden de las filas no está garantizado. | C 01–09; AE 01–09 |
| **OVER** | over | (sobre) | Palabra que convierte una función en window function y define la window. | C 01, 07; AE 07, 08 |
| **Parquet** | Apache Parquet | — | Formato de archivo columnar muy usado en ingeniería de datos. | C 01; AE 00 |
| **parser** | parser | (analizador sintáctico) | Parte del motor que revisa que la consulta esté escrita según la sintaxis de *SQL*. Un error de sintaxis viene del parser. | AE 02, 04 |
| **PARTITION BY** | partition by | (particionar por) | Dentro de `OVER`, divide las filas en grupos para calcular la window function en cada uno. | C 07; AE 07, 08 |
| **pipeline** | pipeline | (flujo de procesamiento) | Secuencia de pasos que transforman datos. Una consulta con varias *CTE* se lee como un pipeline. | C 01, 06; AE 08 |
| **pivote** | pivot | (pivote) | Convertir valores de filas en columnas, normalmente con agregación condicional. | C 04; AE 04 |
| **precedencia** | precedence | (precedencia) | Orden en que se evalúan los operadores. `AND` tiene precedencia sobre `OR`. | C 02; AE 02 |
| **primary key** | primary key | (clave primaria) | Columna, o conjunto de columnas, que identifica de forma única cada fila de una tabla, por ejemplo `users.id`. Una primary key formada por varias columnas se llama compuesta. | C 04, 08; AE 00, 04, 08 |
| **promedio móvil** | moving average | (promedio móvil) | Promedio de las últimas n filas, calculado con `AVG(...) OVER (... ROWS BETWEEN ...)`. | C 07; AE 07 |
| **proyección** | projection | (proyección) | Operación del álgebra relacional que elige las columnas que se conservan. En *SQL* se escribe con la lista de columnas de `SELECT`. | C 01; AE 01, 02 |
| **QUALIFY** | qualify | (calificar) | Cláusula no estándar de algunos motores que filtra directamente por el resultado de una window function. | C 07; AE 07 |
| **rango semiabierto** | half-open range | (rango semiabierto) | Filtro de fechas con `>=` inicio y `<` fin, que no deja fuera las horas del último día. | C 05; AE 05 |
| **RANK** | rank | (rango) | Asigna posiciones; las filas empatadas reciben el mismo número y el siguiente se salta: 1, 2, 2, 4. | C 07; AE 07 |
| **Reconstrucción completa** | full refresh | (reconstrucción completa) | Volver a crear una tabla desde cero (`DROP` + `CREATE TABLE AS`) para actualizarla. | C 09; AE 09 |
| **REFERENCES** | references | (hace referencia a) | Palabra de `FOREIGN KEY ... REFERENCES otra_tabla (columna)` que indica a qué tabla y columna apunta la foreign key. | AE 08 |
| **relación** | relation | (relación) | En el modelo relacional, una tabla. En la teoría, las filas de una relación no se repiten. | C 01; AE 00 |
| **Relacional** | relational database | (base de datos relacional) | Sistema que guarda los datos en tablas con filas y columnas, relacionadas entre sí mediante claves. Sirve para registrar operaciones con reglas estrictas de consistencia. Ejemplos: *PostgreSQL*, *MySQL*, *SQL Server*, *SQLite*. | C 01; AE 00, 01 |
| **restricción** | constraint | (restricción) | Regla que la base de datos verifica en cada escritura para proteger la calidad de los datos, como `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL` o `CHECK`. | C 08; AE 08 |
| **RIGHT JOIN** | right join | (combinación derecha) | Conserva todas las filas de la tabla de la derecha; es el inverso de `LEFT JOIN`. | C 04; AE 04 |
| **ROLLBACK** | rollback | (deshacer) | Instrucción que deshace todos los cambios de una transacción que todavía no se ha confirmado. | AE 08 |
| **ROUND** | round | (redondear) | Redondea un número a la cantidad de decimales indicada. | C 02–09; AE 02–09 |
| **ROW_NUMBER** | row_number | (número de fila) | Numera las filas de la window sin repetir números, aunque haya empates: 1, 2, 3, 4. | C 07, 08; AE 07, 08 |
| **ROWS BETWEEN** | rows between | (filas entre) | Define el marco de una window, por ejemplo `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. | C 07; AE 07 |
| **sandbox** | sandbox | (entorno de pruebas) | Entorno gratuito y limitado de un servicio en la nube. El *sandbox* de *BigQuery* no permite sentencias *DML*. | C 01, 08; AE 08 |
| **schema** | schema | (esquema) | La estructura que se espera de los datos (qué campos hay y de qué tipo). En una base relacional, los schemas también agrupan tablas y views, como carpetas dentro de una base de datos; el nombre completo de una tabla tiene hasta tres niveles: `catálogo.esquema.tabla`. | C 01, 08, 09; AE 00–02, 04, 08, 09 |
| **selección** | selection | (selección) | Operación del álgebra relacional que elige las filas que cumplen una condición. En *SQL* se escribe con `WHERE`. | C 01; AE 01, 02 |
| **SELECT** | select | (seleccionar) | Cláusula que indica qué columnas o expresiones se regresan. | C 01–09; AE 01–09 |
| **sistema de almacenamiento de datos** | data store | (sistema de almacenamiento de datos) | Cualquier sistema que guarda datos para consultarlos después. Hay varios tipos: relacional, de documentos, clave-valor, columnar, de grafos, de series de tiempo, *data warehouse* y *data lake*. | AE 00 |
| **sólo lectura** | read-only | (sólo lectura) | Modo en el que se pueden consultar los datos pero no modificarlos. | C 01–09; AE 01–09 |
| **Spark** | Apache Spark | — | Motor de procesamiento distribuido que lee archivos y puede repartir el trabajo entre varias máquinas de un clúster. | AE 00, 01, 09 |
| **Spark SQL** | Spark SQL | — | Módulo de *Spark* que permite consultar datos con *SQL*. Entiende *ANSI SQL*, así que lo aprendido con *DuckDB* se traslada casi sin cambios. | AE 00, 01 |
| **SQL** | Structured Query Language (SQL) | (lenguaje de consulta estructurado) | Lenguaje declarativo para consultar y transformar datos estructurados: se describe qué resultado se desea y el motor decide cómo calcularlo. | C 01–09; AE 00–09 |
| **staging** | staging area | (área de preparación) | Lugar donde se dejan los datos recibidos antes de cargarlos en su tabla destino. | C 08; AE 08 |
| **star schema** | star schema | (esquema de estrella) | Modelo parcialmente denormalizado, con una tabla de hechos rodeada de tablas de dimensiones. Sigue habiendo joins, pero sencillos y siempre del mismo tipo. | C 09; AE 09 |
| **STRING** | string | (cadena de texto) | Tipo de dato para texto en *BigQuery*, que lo usa en lugar de `VARCHAR(n)`. | C 08; AE 08 |
| **subconsulta** | subquery | (subconsulta) | Consulta dentro de otra. Puede usarse como un valor, como una lista o como una tabla. | C 06; AE 04, 06, 09 |
| **subconsulta correlacionada** | correlated subquery | (subconsulta correlacionada) | Subconsulta que hace referencia a la consulta exterior y se evalúa, conceptualmente, por cada fila. | C 06; AE 06 |
| **subconsulta escalar** | scalar subquery | (subconsulta escalar) | Subconsulta que regresa un solo valor (una fila y una columna) y se usa donde iría un valor, por ejemplo en `WHERE precio > (SELECT AVG(precio) FROM products)`. | C 06; AE 06, 09 |
| **SUM** | sum | (suma) | Suma los valores de una columna. | C 03–09; AE 02–09 |
| **tabla** | table | (tabla) | Estructura que organiza datos en filas y columnas. Cada fila es un registro y cada columna tiene un nombre y un tipo de dato. | C 01–05, 08, 09; AE 00–09 |
| **tabla ancha** | wide table (One Big Table) | (tabla ancha) | Tabla con los hechos y los atributos de todas sus dimensiones juntos. Es el extremo de la denormalización y es eficiente en motores columnares. | C 09; AE 08, 09 |
| **tabla de hechos** | fact table | (tabla de hechos) | En un star schema, la tabla de eventos medibles, como cada artículo vendido. | C 09; AE 09 |
| **tabla derivada** | derived table | (tabla derivada) | Subconsulta escrita en `FROM`, que se usa como si fuera una tabla. | C 06; AE 04, 06 |
| **TheLook** | TheLook eCommerce | — | Conjunto de datos sintéticos de una tienda de ropa en línea que usa el taller, con las tablas `users`, `orders`, `order_items`, `products` y `distribution_centers`. | C 01–09; AE 00–09 |
| **ticket promedio** | average ticket | (ticket promedio) | Venta promedio por orden. | C 03, 09; AE 03, 09 |
| **TIMESTAMP** | timestamp | (marca de tiempo) | Tipo de dato para una fecha con hora, por ejemplo `TIMESTAMP '2024-03-15 16:30:00'`. | C 01, 05, 07; AE 00, 01, 05, 07 |
| **tipo de dato** | data type | (tipo de dato) | Clase de valores que puede guardar una columna, por ejemplo `INTEGER` (números enteros), `VARCHAR` (texto), `DECIMAL` (números con decimales), `DATE` o `TIMESTAMP`. | C 01, 05; AE 00–02, 05 |
| **transacción** | transaction | (transacción) | Grupo de operaciones que se ejecuta como una sola unidad: o se aplican todas o no se aplica ninguna. | C 01; AE 00, 01, 08 |
| **Transaccional** | transactional | (transaccional) | Uso centrado en registrar operaciones individuales. Es lo que se llama *OLTP*. | C 01, 04, 09; AE 00, 01, 04, 09 |
| **UNBOUNDED PRECEDING** | unbounded preceding | (sin límite hacia atrás) | Límite del marco de una window: desde la primera fila de la partición. | C 07; AE 07 |
| **UNION ALL** | union all | (unir todo) | Apila los resultados de dos consultas y conserva las filas repetidas. | C 06, 08; AE 06, 08 |
| **UNION DISTINCT** | union distinct | (unir sin repetidos) | Apila los resultados de dos consultas y elimina las filas repetidas. `UNION` sin calificativo equivale a `UNION DISTINCT`. | C 06; AE 06 |
| **UPDATE** | update | (actualizar) | Modifica valores de filas existentes. Sin `WHERE`, modifica todas las filas. | C 08; AE 07–09 |
| **upsert** | upsert (update or insert) | (actualizar o insertar) | Operación que actualiza un registro si existe y lo inserta si no existe, como hace `MERGE`. | C 08; AE 08 |
| **USING** | using | (usando) | En `MERGE`, indica el lote de cambios que se aplica a la tabla destino. | C 08; AE 08 |
| **UTC** | Coordinated Universal Time (UTC) | (tiempo universal coordinado) | Hora de referencia internacional, sin zona horaria local. | C 05; AE 05 |
| **VARCHAR** | variable character (VARCHAR) | (texto de longitud variable) | Tipo de dato para texto. En el estándar, `VARCHAR(n)` limita el texto a n caracteres; *DuckDB* acepta la n pero la ignora, así que `VARCHAR(5)` admite textos más largos. Para limitar la longitud en *DuckDB*, se agrega una restricción `CHECK (length(columna) <= n)`. | C 08; AE 00, 01, 03, 08 |
| **view** | view | (vista) | Consulta guardada con nombre. No almacena datos: cada vez que se consulta, ejecuta la consulta original sobre los datos actuales. | C 01, 06, 08, 09; AE 01, 07–09 |
| **WHEN MATCHED** | when matched | (cuando coincide) | En `MERGE`, indica qué hacer con las filas del lote que ya existen en la tabla destino, normalmente `UPDATE`. | C 08; AE 08 |
| **WHEN NOT MATCHED** | when not matched | (cuando no coincide) | En `MERGE`, indica qué hacer con las filas del lote que no existen en la tabla destino, normalmente `INSERT`. | C 08; AE 08 |
| **WHERE** | where | (donde) | Cláusula que conserva sólo las filas que cumplen una condición. Filtra filas antes de agrupar. | C 01–09; AE 01–09 |
| **window** | window | (ventana) | Conjunto de filas relacionadas sobre el que se calcula una window function. | C 07; AE 07 |
| **window function** | window function | (función de ventana) | Función que calcula un valor sobre un conjunto de filas relacionadas sin colapsarlas: cada fila conserva su detalle y recibe además el resultado. | C 01, 07, 08; AE 06, 07 |
| **WITH** | with | (con) | Cláusula que define una o varias *CTE*. | C 01, 04–09; AE 04–09 |

---

<p style="text-align: center"><a rel="license" href="http://creativecommons.org/licenses/by/4.0/"><img alt="Licencia Creative Commons" style="border-width:0" src="https://i.creativecommons.org/l/by/4.0/80x15.png" /></a><br />Esta obra está bajo una <a rel="license" href="http://creativecommons.org/licenses/by/4.0/">Licencia Creative Commons Atribución 4.0 Internacional</a>.</p>
<p style="text-align: center">&copy; José Luis Chiquete Valdivieso. 2017-2027.</p><p style="text-align: center"><img src="../img/logo_pythonista_mini.png" alt="Pythonista" height="72"> <img src="../img/logo_cloudevel_mini.png" alt="Cloudevel" height="72"></p><p style="text-align: center">Pythonista® es una marca registrada.</p><p style="text-align: center">Cloudevel® es una marca registrada.</p>
