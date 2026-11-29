# Guion de demostración - Práctica 2

Duración objetivo: 7-9 minutos. Grabar el navegador con CloudShell y AWS Console visibles. Antes de iniciar, tener el proyecto desplegado y pestañas de AWS Console: S3, DynamoDB, Step Functions, Lambda y API Gateway.

## Preparación (no necesariamente grabada)

1. Confirmar identidad: `aws sts get-caller-identity`.
2. Desplegar: `chmod +x deploy.sh start_logging.sh verify_api.sh teardown.sh && ./deploy.sh`.
3. Cargar variables: `source .deployment.env`.
4. Abrir AWS Console en la región indicada por `AWS_REGION`.

## Grabación

1. **0:00-0:40 - Contexto.** Presentar al equipo y el diagrama del reporte. Explicar: OpenSSH -> S3 -> Step Functions -> Map/Choice -> DynamoDB -> HTTP API.
2. **0:40-1:20 - Infraestructura.** En CloudFormation, mostrar el stack; en AWS Console mostrar el bucket, las tablas `Logs` y `SecurityAlerts`, la máquina de estados, las siete Lambdas y el HTTP API con las rutas `GET /alerts` y `GET /logs`.
3. **1:20-2:50 - Ingesta visible.** En la terminal ejecutar `./start_logging.sh 30`. Mientras se imprimen los uploads, abrir S3 y actualizar la vista de `batches/` para mostrar archivos nuevos. No cortar el intervalo de 30 segundos: debe verse por lo menos un segundo batch.
4. **2:50-4:10 - Clasificación.** Abrir una ejecución completada en Step Functions, modo **Graph**. Mostrar `SplitBatch`, el estado `Map`, `Classify`, el `Choice` `Suspicious?` y ambos caminos de escritura. Mencionar que `Invalid user` y `POSSIBLE BREAK-IN ATTEMPT` van a SecurityAlerts y que los estados de escritura tienen Retry.
5. **4:10-5:00 - Datos.** Actualizar las tablas DynamoDB. Mostrar elementos normales en `Logs`, alertas en `SecurityAlerts` y el GSI `RecentLogsByLastModified` de Logs.
6. **5:00-5:50 - API.** Ejecutar `./verify_api.sh 10`. Dejar visibles las respuestas de `GET /alerts` y `GET /logs?top=10`; señalar los campos de cada alerta y que los logs se obtienen con Query descendente al GSI.
7. **5:50-6:40 - Código.** Mostrar brevemente `infra/template.yaml`, `start_logging.sh` y el README. Señalar infraestructura como código, lote de 1 KiB, límite de 30 segundos, Map, Choice, Retry y teardown.
8. **6:40-9:00 - Limpieza.** Ejecutar `./teardown.sh` y mostrar el mensaje final. Esperar el borrado real del stack, que puede tardar varios minutos. Actualizar CloudFormation o S3 para confirmar que ya no existen los recursos. Si la espera acerca el video al límite de diez minutos, comprimir únicamente este tramo, conservando el comando inicial y la confirmación final.

Con una ingesta de `logs/OpenSSH-demo.log` y tablas vacías se esperan tres objetos S3, tres ejecuciones exitosas, 18 elementos en Logs y seis en SecurityAlerts. Esperar la actualización del GSI antes de consultar `/logs`. La clasificación literal no considera sospechosa una línea que solo contenga `invalid user` en minúsculas.

## Evidencia mínima antes de cerrar

- Dos objetos o más creados en `batches/` con al menos 30 segundos entre ellos.
- Una ejecución correcta mostrada en Graph con Map y Choice.
- Datos visibles en ambas tablas DynamoDB.
- Respuestas de ambos endpoints.
- Mensaje `Teardown complete` y confirmación visual de recursos eliminados.
