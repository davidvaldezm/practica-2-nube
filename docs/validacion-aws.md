# Validación real en AWS - Equipo 2

Fecha de ejecución: 29 de noviembre de 2026. Región: us-east-1. Entorno: AWS Academy, con el rol preconfigurado LabRole.

## Evidencia obtenida

- Siete pruebas locales ejecutadas correctamente dentro de CloudShell.
- Stack `practica2-equipo2-demo` en `CREATE_COMPLETE`.
- Bucket S3 con prefijo `batches/` y notificación a Lambda.
- Siete Lambdas Python 3.12 creadas.
- Dos tablas DynamoDB y GSI `RecentLogsByLastModified` de Logs.
- Máquina de estados `practica2-equipo2-classification` con Map y Choice.
- Dos rutas HTTP API, cada una con su Lambda de consulta.
- Prueba previa: tres lotes, 18 logs normales y seis alertas.
- Ingesta grabada con `./start_logging.sh 30`: tres lotes nuevos de aproximadamente 1 KiB, con 30 segundos de espera entre cargas. Los tamaños observados fueron 987, 1011 y 442 bytes; el último contiene las líneas restantes.
- Seis ejecuciones de Step Functions exitosas en total.
- Vista Graph grabada: iteración normal hacia WriteLog e iteración con `Invalid user` hacia WriteAlert.
- Conteos finales: 36 registros en Logs y 12 en SecurityAlerts, correspondientes a las dos ingestas.
- `GET /alerts`: 12 alertas, con id, timestamp, host, log y severity.
- `GET /logs?top=3`: tres elementos del lote más reciente; LastModified de S3 conservado en UTC.
- Código grabado: Query al GSI con Limit y ScanIndexForward=false; Retry en las dos tareas de escritura.

## Limpieza comprobada

Se ejecutó `teardown.sh` y se obtuvo `Teardown complete: application stack and artifact bucket were removed.` Las consultas posteriores devolvieron listas vacías para las Lambdas, tablas, buckets, máquinas de estados y HTTP APIs con el prefijo del proyecto. También se solicitó borrar el stack vacío del intento inicial, revertido por la restricción `iam:CreateRole`. LabRole se conservó por ser compartido por el laboratorio.

## Video final

`Practica-02-demostracion-Equipo-2.mp4`: 9 minutos y 20 segundos, 1920 x 1200, con narración sintética en español. La captura muestra la consola real de AWS. Solo se abreviaron 40 segundos de espera durante el borrado del stack; se conservaron el inicio de teardown y las confirmaciones finales. Los intervalos de ingesta y sus horas de llegada a S3 no se aceleraron.

El MP4 se entrega dentro del ZIP final y por separado; no se agrega al historial Git por ser un artefacto de video. El código, reporte y esta validación están en el repositorio.
