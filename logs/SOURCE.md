# Fuente de los datos

`OpenSSH-demo.log` contiene las primeras 24 líneas del archivo `OpenSSH_2k.log` del proyecto Loghub de LogPAI. Solo se quitaron espacios finales. Son registros de OpenSSH del conjunto utilizado por la práctica.

- Proyecto y atribución: https://github.com/logpai/loghub
- Fuente original: https://github.com/logpai/loghub/blob/master/OpenSSH/OpenSSH_2k.log
- Datos completos: https://raw.githubusercontent.com/logpai/loghub/master/OpenSSH/OpenSSH_2k.log

La muestra contiene 18 líneas normales y seis sospechosas según las dos cadenas que exige la práctica. Es una clasificación literal: `invalid user` en minúsculas no coincide con `Invalid user`.

`openssh-example.log` es un fixture sintético anterior, conservado para pruebas manuales. La demostración usa por defecto el archivo real de Loghub.
