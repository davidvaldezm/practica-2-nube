# Práctica 2 - Logging System

Sistema serverless para ingerir batches de OpenSSH, clasificar líneas sospechosas y consultarlas por HTTP. Está diseñado para cumplir la Práctica 2 de Desarrollo en la Nube.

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
PROJECT_NAME=practica2-equipo7 STACK_NAME=practica2-equipo7 ./deploy.sh
```

## Generar batches y comprobar la API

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

El archivo incluido en `logs/openssh-example.log` contiene registros normales y tres líneas sospechosas para una demostración mínima. En la consola de AWS debes ver objetos en `batches/`, ejecuciones de la máquina de estados, registros en ambas tablas y las rutas HTTP configuradas.

## Consultas manuales

```bash
source .deployment.env
curl "$API_URL/alerts"
curl "$API_URL/logs?top=5"
```

`GET /alerts` devuelve `id`, `timestamp`, `host`, `log` y `severity`. `GET /logs?top=N` limita N a 1-1000 y consulta el GSI con la clave fija `GSI1PK=LOG`, `Limit=N` y `ScanIndexForward=false`; no hace Scan.

## Validaciones rápidas antes de desplegar

```bash
python -m compileall -q src
grep -nE '"Type": "(Map|Choice)"|"Retry"|RecentLogsByLastModified' infra/template.yaml
```

## Limpieza obligatoria

Cuando termines el video, ejecuta lo siguiente desde la raíz. Primero borra los objetos de S3, luego espera la eliminación del stack y finalmente elimina el bucket de artefactos:

```bash
./teardown.sh
```

El mensaje final confirma que se eliminaron el stack de aplicación y el bucket de artefactos. Si el comando se interrumpe, vuelve a ejecutarlo: es seguro mientras `.deployment.env` siga presente.

## Reporte

El borrador de dos páginas está en `report/REPORTE_BORRADOR.md`. Completa número de equipo e integrantes, exporta a PDF sin portada y agrega capturas como anexos si las necesitas. El texto principal ya explica el batch de 1 KiB, Map, Choice, Retry, GSI y endpoints.

## Publicar en GitHub

Este directorio ya es un repositorio Git local. Tras crear un repositorio vacío en GitHub (por ejemplo `practica-2-nube`), publícalo con:

```bash
git remote add origin https://github.com/TU_USUARIO/practica-2-nube.git
git branch -M main
git push -u origin main
```
