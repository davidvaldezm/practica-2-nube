# Práctica 2 - Logging System

Sistema serverless para ingerir batches de OpenSSH, clasificar líneas sospechosas y consultarlas por HTTP. Está diseñado para cumplir la Práctica 2 de Desarrollo en la Nube.

**Equipo 2:** David Valdez, Vittorio Catino y Juan Pablo Gutiérrez.

Validado en AWS Academy el 29 de noviembre de 2026. La demostración real y la limpieza terminaron correctamente; los resultados están en [docs/validacion-aws.md](docs/validacion-aws.md). El video final dura 9:20 y se entrega como MP4 separado y dentro del ZIP de entrega.

## Arquitectura

```text
start_logging.sh -> S3 (batches/*.log) -> Lambda starter -> Step Functions
                                                     -> split batch Lambda
                                                     -> Map -> classify Lambda
                                                              -> Choice
                                                                 |- SecurityAlerts
                                                                 `- Logs + GSI
HTTP API: GET /alerts -> get_alerts Lambda -> SecurityAlerts
          GET /logs?top=N -> get_logs Lambda -> Logs GSI (Query descendente)
```

`infra/template.yaml` crea el bucket, las dos tablas DynamoDB, el GSI `RecentLogsByLastModified`, siete Lambdas, Step Functions y un HTTP API. El estado `Map` procesa una línea por iteración; `Choice` enruta por `is_suspicious`; ambas tareas de escritura tienen `Retry` exponencial.

## Requisitos

- Bash (Git Bash, WSL o CloudShell).
- AWS CLI v2 autenticado (`aws sts get-caller-identity`).
- Permisos para CloudFormation, S3, Lambda, IAM, DynamoDB, Step Functions y API Gateway.
- `curl` y Python para formatear las respuestas de la API.

Si `aws sts get-caller-identity` indica que no hay credenciales, inicia sesión con el método que use tu cuenta (por ejemplo `aws login` o un perfil SSO) y verifica de nuevo antes de desplegar.

## Despliegue

Desde la raíz del repositorio:

```bash
chmod +x deploy.sh start_logging.sh verify_api.sh teardown.sh
./deploy.sh
source .deployment.env
```

El despliegue crea también un bucket temporal de artefactos para empaquetar el código Lambda. Los nombres exactos de recursos y la URL de la API se imprimen y quedan en `.deployment.env`; este archivo contiene información específica de la cuenta y no se versiona.

Si debes reutilizar otro nombre para evitar colisiones, ejecútalo así:

```bash
PROJECT_NAME=practica2-equipo2 STACK_NAME=practica2-equipo2 ./deploy.sh
```

## Generar batches y comprobar la API

En AWS Academy, si la cuenta no permite `iam:CreateRole`, usa el rol preconfigurado del laboratorio (debe confiar en Lambda y Step Functions):

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
EXISTING_ROLE_ARN="arn:aws:iam::$ACCOUNT_ID:role/LabRole" ./deploy.sh
```

El parámetro `ExistingRoleArn` evita crear los tres roles IAM y conserva el rol compartido durante el teardown. En una cuenta con permisos IAM, el despliegue predeterminado crea los roles dedicados.

El script conserva el batch objetivo de **1,024 bytes** y rechaza intervalos menores de 30 segundos, como pide la práctica:

```bash
./start_logging.sh 30
# Espera a que Step Functions termine las ejecuciones.
./verify_api.sh 10
```

Para usar el archivo real proporcionado en clase sin cambiar el repositorio:

```bash
LOG_FILE=/ruta/al/loghub-openssh.log ./start_logging.sh 30
```

El archivo predeterminado `logs/OpenSSH-demo.log` contiene las primeras 24 líneas del dataset real Loghub OpenSSH: 18 normales y seis sospechosas. La procedencia está documentada en `logs/SOURCE.md`. En la consola de AWS debes ver objetos en `batches/`, ejecuciones de la máquina de estados, registros en ambas tablas y las rutas HTTP configuradas.

El dataset completo puede descargarse con `curl -fL https://raw.githubusercontent.com/logpai/loghub/master/OpenSSH/OpenSSH_2k.log -o logs/OpenSSH_2k.log` y usarse mediante `LOG_FILE=logs/OpenSSH_2k.log ./start_logging.sh 30`. Para el video se usa la muestra de 24 líneas, que conserva los lotes de 1 KiB y permite completar la ingesta en aproximadamente un minuto.

Los reintentos reconocen `DynamoDBThrottlingError`: las Lambdas convierten los errores de capacidad en esa excepción explícita, que Step Functions reintenta con espera exponencial. Los grupos de logs de las siete Lambdas también pertenecen al stack y se eliminan durante la limpieza.

## Consultas manuales

```bash
source .deployment.env
curl "$API_URL/alerts"
curl "$API_URL/logs?top=5"
```

`GET /alerts` devuelve `id`, `timestamp`, `host`, `log` y `severity`. `GET /logs?top=N` limita N a 1-1000 y consulta el GSI con la clave fija `GSI1PK=LOG`, `Limit=N` y `ScanIndexForward=false`; no hace Scan.

## Validaciones rápidas antes de desplegar

```bash
chmod +x validate.sh
./validate.sh
```

## Limpieza obligatoria

Cuando termines el video, ejecuta lo siguiente desde la raíz. Primero borra los objetos de S3, luego espera la eliminación del stack y finalmente elimina el bucket de artefactos:

```bash
./teardown.sh
```

El mensaje final confirma que se eliminaron el stack de aplicación y el bucket de artefactos. Si el comando se interrumpe, vuelve a ejecutarlo: es seguro mientras `.deployment.env` siga presente.

## Reporte final

El reporte final está en `output/pdf/Practica-02-reporte.pdf`: tiene una página, no tiene portada, identifica al Equipo 2 y contiene el diagrama de arquitectura y una descripción de 202 palabras. `report/build_report.py` permite regenerarlo. Puedes agregar capturas como anexos si son necesarias.

## Publicar en GitHub

El repositorio de entrega está publicado en [github.com/davidvaldezm/practica-2-nube](https://github.com/davidvaldezm/practica-2-nube). Antes de enviarlo al profesor, verifica que tenga acceso al repositorio privado o cambia su visibilidad desde GitHub.
