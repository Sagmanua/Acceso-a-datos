# Práctica de biblioteca en red

## Ubuntu y Windows en VirtualBox

Crea `Ubuntu-Biblioteca` con Ubuntu Server 24.04, OpenSSH, 2 CPU, 2 GB de RAM y un disco de 20 GB. Crea `Windows-Cliente` con Windows 11, 2 CPU, 4 GB de RAM y un disco de 64 GB. Configura el adaptador 1 de ambas VMs en modo puente sobre la misma tarjeta física. Si la red del aula impide el puente, conecta ambas VMs a la misma Red NAT de VirtualBox, como indica el enunciado.

En Ubuntu, localiza su IPv4 con `ip -4 -br addr`. En PowerShell de Windows, comprueba la conexión. Sustituye la IP del ejemplo por la real.

```powershell
$env:IP_VM = "192.168.1.50"
ipconfig
ping $env:IP_VM
ssh "alumno@$env:IP_VM"
```

## Servidor Ubuntu

Instala Docker en Ubuntu. Vuelve a iniciar sesión por SSH tras añadir el usuario al grupo.

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
mkdir -p ~/biblioteca
```

Copia `docker-compose.yml` a `~/biblioteca` en Ubuntu, por ejemplo con `scp .\docker-compose.yml "alumno@${env:IP_VM}:biblioteca/"` desde la raíz del ZIP extraído en Windows. En la sesión SSH, arranca y comprueba los servicios.

```bash
cd ~/biblioteca
docker compose config
docker compose up -d
docker compose ps
docker compose logs mysql mongo
```

Espera a que MySQL esté listo antes de ejecutar los clientes. La configuración del enunciado publica una instancia de MongoDB sin autenticación. Úsala en una red de laboratorio aislada. Los programas CRUD reinician la colección y las tablas de la práctica en cada ejecución.

## Cliente Windows

Instala Node.js LTS y Python 3 dentro de Windows. Extrae el ZIP dentro de la VM y abre PowerShell en su carpeta raíz. Configura `IP_VM` en cada nueva sesión de PowerShell.

```powershell
$env:IP_VM = "192.168.1.50"
Test-NetConnection $env:IP_VM -Port 27017
Test-NetConnection $env:IP_VM -Port 3306

cd mongo
npm.cmd install mongodb
node app.js

cd ..\orm
python -m pip install "SQLAlchemy>=2,<3" pymysql cryptography
python biblioteca_orm.py
python transaccion.py
```

MongoDB inserta tres documentos, muestra los dos publicados antes de 1900, corrige el autor de La Regenta y elimina Nada. En MySQL quedan El Quijote, prestado a Ana Pons, y La Regenta, disponible y con el autor corregido. La transacción muestra 2 libros antes y 2 después del rollback.

## Comprobación de persistencia

Desde Ubuntu, en `~/biblioteca`, recrea los contenedores con `docker compose down` y `docker compose up -d`. Espera a que los servicios estén listos y ejecuta estas consultas antes de repetir los programas CRUD.

```bash
docker compose exec mongo mongosh biblioteca --quiet --eval 'db.libros.find().toArray()'
docker compose exec mysql mysql -u alumno -p biblioteca -e 'SELECT l.titulo, l.autor, l.anio, s.nombre AS socio FROM libros l LEFT JOIN socios s ON l.socio_id = s.id ORDER BY l.anio;'
```

La contraseña MySQL del laboratorio es `alumno123`. Ambas consultas deben devolver dos libros. Captura la configuración de puente, la conexión SSH, la salida de ambos clientes, el rollback y el resultado tras recrear los contenedores para documentar la ejecución en tus VMs.

## Comparación

MongoDB guarda documentos en una colección. El Quijote puede tener un campo `generos` que La Regenta omite. El cliente usa filtros y operadores del driver, como `$lt` y `$set`. MySQL guarda filas con columnas y restricciones comunes. SQLAlchemy traduce los cambios de los objetos a SQL y enlaza libros y socios mediante la clave ajena `socio_id`. El rollback revierte toda la transacción cuando falta un título. Los volúmenes de Compose conservan los datos de ambos motores al recrear los contenedores.
