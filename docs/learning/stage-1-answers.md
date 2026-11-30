# Etapa 1 – Respuestas de comprensión

## Sesión 2026-11-30: Docker Compose

### P1. Si ejecutas `docker compose down` y luego `up -d`, ¿siguen los artículos?

**Tu respuesta:** Sí. `down` borra el contenedor pero no el volumen, y los datos están en
el volumen.

**Corrección:** Correcto. Solo `docker compose down -v` borra también el volumen.

### P2. ¿Por qué la contraseña va en `.env` y no en `docker-compose.yml`?

**Tu respuesta:** Los datos sensibles no se suben al repositorio. Se usan variables de
entorno, y por eso el archivo `.env`, que no se sube.

**Corrección:** Correcto. `docker-compose.yml` sí va al repo; `.env` está en `.gitignore`.
`.env.example` sirve de plantilla sin secretos reales.

### P3. ¿Qué cambiaría si en `ports` quitáramos el `127.0.0.1:`?

**Tu respuesta:** El orden es `IP de la Mac : puerto de la Mac : puerto del contenedor`.
Sin la IP, el contenedor no sabría dónde conectarse.

**Corrección:** El orden es correcto. La conclusión no: `"5432:5432"` también funciona.
Sin IP, Docker escucha en todas las interfaces de la Mac (`0.0.0.0`), así que cualquier
equipo de tu misma red wifi podría intentar conectarse a la base. Con `127.0.0.1` solo
tu propio equipo puede. Además, la dirección es al revés: no es el contenedor el que se
conecta, son los programas de tu Mac (Python, psql) los que entran al contenedor por ese
puerto.

### P4. Otro proyecto también usa el puerto 5432 de la Mac. ¿Qué pasa y qué cambiarías?

**Tu respuesta:** Usaría otro puerto en la Mac, por ejemplo 5431 (o otra IP, pero prefiero
el puerto).

**Corrección:** Correcto. El segundo contenedor no arranca ("port is already allocated"),
porque un puerto de la Mac solo puede tenerlo un programa. Se cambia solo el lado de la
Mac: `POSTGRES_PORT=5431` en `.env` produce `127.0.0.1:5431:5432`. El puerto del
contenedor sigue siendo 5432. Python también tiene que conectarse al 5431. Cambiar la IP
en la Mac es posible pero requiere configurar direcciones extra; el puerto es lo práctico.

### ¿Quién "espera conexiones" dentro del contenedor?

**Aclaración:** Postgres mismo: es un servidor que escucha en el puerto 5432 dentro del
contenedor. Docker solo reenvía lo que llega al puerto de la Mac hacia ese puerto del
contenedor.

### Servidor, bases de datos y tablas

**Aclaración:** servidor Postgres → bases de datos → esquemas (`public`) → tablas. Una API
suele conectarse a una sola base. Una consulta no puede hacer JOIN entre dos bases.

### P5. ¿Los resultados de evaluación van en una base nueva o en `legal_assistant`?

**Tu respuesta:** En la misma base: son del mismo proyecto y las tablas están vinculadas
por relaciones, que salen al diseñar la base.

**Corrección:** Correcto. La relación concreta será una clave foránea: cada resultado
apunta al artículo recuperado en `articles`. Matiz: "siempre en la misma base" no es una
regla absoluta. Se usan bases separadas para aislar cosas que no deben mezclarse, por
ejemplo una base de tests que se borra en cada ejecución, o dos proyectos distintos.

## Tabla `articles` (schema.sql)

### P6. ¿Por qué `UNIQUE (norm_id, number)` y no `UNIQUE (number)`?

**Tu respuesta:** Cada norma tiene sus propios números; con solo el número, artículos de
normas distintas chocarían.

**Corrección:** Correcto. Con `UNIQUE (number)` solo podría existir un "artículo 1" en
toda la tabla: el art. 1 de la segunda norma sería rechazado.

### P7. ¿Qué no se podría guardar si `number` fuera `INTEGER`?

**Tu respuesta:** Los artículos que llevan letras.

**Corrección:** Correcto: `8-A` (Ley 27735), `1-A` (DS 004-97-TR) y `unico` (Ley 32322).

### P8. El PDF del TUO empieza con los 3 artículos del decreto que lo aprueba. ¿Qué pasa
al llegar al segundo "Artículo 1"?

**Tu respuesta:** Usaría algún sufijo.

**Corrección:** Primero, qué pasa: Postgres rechaza la fila por `UNIQUE` y el script se
detiene con error (la red de seguridad funciona). Un sufijo sirve, pero importa dónde:
en `number` ("1-decree") mezclaría dos normas en una. Si se guardan, lo limpio es otro
`norm_id`. Decisión (confirmada): no cargar los 3 artículos del decreto aprobatorio, porque
no contienen derechos y solo meterían ruido en la búsqueda; `questions.yaml` ya define
que `ds-001-97-tr` significa los artículos del TUO.

## Sesión 2026-12-01: conexión desde Python

### Duda: ¿`localhost` es un servidor?

**Tu pregunta:** `localhost` no es un servidor que escuche conexiones como Node.js o
Spring Boot, ¿no?

**Aclaración:** Correcto. "Servidor" puede significar la máquina o el programa que escucha
en un puerto. `localhost` es un nombre para "esta misma máquina" (IP `127.0.0.1`). El
servidor es el programa Postgres. `host` responde en qué máquina vive ese programa.

**Tu resumen (correcto):** Python envía las solicitudes al puerto 5432 de la Mac. Docker
escucha en ese puerto y las reenvía al puerto 5432 del contenedor, donde las recibe
Postgres.

## `connection.py`

### P9. ¿Qué pasa al ejecutar `database_conninfo()` sin `--env-file`?

**Tu respuesta:** Sin `--env-file` no se cargan las variables. `host` y `port` usarían sus
valores por defecto. `dbname`, `user` y `password` quizás serían undefined/null y
`make_conninfo` fallaría. `print` no llegaría a ejecutarse. La traza de error aparece en
consola, pero no sé quién la muestra.

**Corrección:** Casi todo correcto (los valores por defecto, que `print` no se ejecuta).
Dos ajustes:
- `os.environ["POSTGRES_DB"]` no devuelve `None`: lanza `KeyError` en ese mismo momento
  (línea 11). `make_conninfo` nunca llega a llamarse. Solo `os.environ.get("X")` sin valor
  por defecto devolvería `None`.
- La traza la muestra el propio intérprete de Python: si nadie captura la excepción, sube
  hasta arriba, Python imprime el traceback en stderr y termina con código de salida 1.
- `os` siempre está disponible: `-c` ejecuta el texto como un programa Python normal, y el
  `import os` de `connection.py` se ejecuta igual.

Ejecución real: `KeyError: 'POSTGRES_DB'` en `connection.py` línea 11, exit code 1.

### P10. `.env` con `POSTGRES_PORT=5433`, Docker sigue en `127.0.0.1:5432:5432`. ¿Dónde falla?

**Tu respuesta:** La función no falla, pero la API no se puede conectar porque el puerto es
distinto, así que el contenedor nunca recibe ninguna petición.

**Corrección:** Correcto. `database_conninfo()` solo arma el texto (con `port=5433`), así que
no falla. El error aparece al conectarse: en la Mac nadie escucha en el 5433 (Docker escucha
solo en el 5432), el sistema operativo rechaza la conexión y psycopg lanza un error tipo
"connection refused". La petición ni siquiera llega a Docker.

### P11. En AWS (ECS + RDS) nadie configura `POSTGRES_HOST`. ¿Qué pasa?

**Tu respuesta:** Se usa `127.0.0.1`, la API intenta conectarse a su propia máquina y no
llega a Postgres. Duda: no tengo claro cómo funcionan ECS y RDS ni si están separados.

**Corrección:** Correcto. ECS Fargate ejecuta el contenedor de la API; RDS es un Postgres
administrado por AWS en otra máquina, con su propia dirección (endpoint). Dentro de ECS,
`127.0.0.1` es la propia tarea de la API, donde nadie escucha en el 5432, así que la
conexión se rechaza. Solución: definir `POSTGRES_HOST` con el endpoint de RDS en la
configuración de la tarea de ECS. Además, la red de AWS debe permitir el tráfico de la API
a RDS por el puerto 5432 (se verá en la etapa 8).

### Duda: EC2, ECS y Fargate

**Tu resumen (correcto, con un matiz):** ECS es un orquestador de contenedores que puede
usar EC2 o Fargate. EC2 es como un VPS. Fargate es una máquina virtual prestada por AWS.

**Matiz:** ECS es un servicio de AWS, no un programa que se instala. No ejecuta los
contenedores, ordena ejecutarlos y mantiene el estado pedido (se parece a Docker Compose
en la nube, que además vigila y repara). Fargate sí usa una máquina virtual aislada para
cada tarea, pero nunca la ves ni entras a ella. Pagas por la CPU y la memoria por segundo
mientras la tarea corre ("serverless" = sin servidor que administrar, no sin servidor).
