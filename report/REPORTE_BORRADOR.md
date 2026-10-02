# Práctica 2: Logging System

**Equipo:** [número de equipo]  
**Integrantes:** [nombre 1], [nombre 2]  
**Materia:** Desarrollo en la Nube  
**Fecha:** 1 de octubre de 2026

## Descripción del proyecto (revisar y exportar a PDF)

Se implementó un sistema serverless para ingerir y clasificar logs de OpenSSH. El script `start_logging.sh` lee el archivo de ejemplo línea por línea y forma lotes de aproximadamente 1 KiB. Cada lote se sube al bucket de Amazon S3 en intervalos configurables; para la demostración se usa un intervalo de 30 segundos, que permite observar la creación gradual de objetos. Al llegar un archivo con prefijo `batches/`, una notificación de S3 invoca una Lambda que inicia una ejecución de AWS Step Functions.

La máquina de estados descarga el lote mediante una Lambda y lo divide en líneas. Un estado Map procesa cada línea de forma independiente. La Lambda de clasificación marca como sospechosos los mensajes que contienen `Invalid user` o `POSSIBLE BREAK-IN ATTEMPT`; los demás son normales. Después, un estado Choice envía cada resultado a la Lambda de escritura correspondiente. Los registros sospechosos se guardan en la tabla DynamoDB `SecurityAlerts` y los normales en `Logs`. Ambas tareas de escritura incluyen una política Retry exponencial para atender errores de throttling.

La tabla `Logs` usa el GSI `RecentLogsByLastModified`, con una clave de partición fija y la hora real de llegada del objeto a S3 como clave de ordenamiento. Así, `GET /logs?top=N` ejecuta Query con `ScanIndexForward=false`, en vez de Scan. El HTTP API también ofrece `GET /alerts`, que devuelve id, timestamp, host, log y severity. Toda la infraestructura se despliega con CloudFormation y se elimina con `teardown.sh`.

> Antes de exportar: sustituye los datos entre corchetes y agrega capturas como anexos si las necesitas. El texto principal tiene aproximadamente 225 palabras.

```mermaid
flowchart LR
  A[OpenSSH log] --> B[start_logging.sh\n~1 KiB cada 30 s]
  B --> C[S3: batches/]
  C --> D[Lambda: start execution]
  D --> E[Step Functions]
  E --> F[Lambda: split batch]
  F --> G[Map: classify line]
  G --> H{Choice: suspicious?}
  H -->|yes| I[DynamoDB\nSecurityAlerts]
  H -->|no| J[DynamoDB Logs\nGSI LastModified]
  I --> K[GET /alerts]
  J --> L[GET /logs?top=N]
  K --> M[HTTP API]
  L --> M
```
