<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 3</p>

# Preparar el acceso a los entornos de revisión y producción en AWS

<p class="criterios">Criterios de evaluación: c</p>

La API `api-citas` se desplegará en dos servidores: uno de revisión y otro de producción. En esta actividad los creáis y decidís quién puede entrar en cada uno y con qué permisos. Cada servidor tiene dos perfiles:

| Usuario | Para qué | Puede |
|---|---|---|
| `administrador` | Mantener el servidor | Todo, con `sudo` |
| `despliegue` | Lo usa GitHub para desplegar | Solo usar Docker, sin `sudo` |

## 1. Claves SSH

En vuestro portátil, una clave para el administrador y una de despliegue por entorno:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/administrador -C administrador
ssh-keygen -t ed25519 -f ~/.ssh/despliegue_revision -C despliegue-revision
ssh-keygen -t ed25519 -f ~/.ssh/despliegue_produccion -C despliegue-produccion
```

## 2. Servidores

Arrancad el Learner Lab y cread dos instancias EC2 con estos datos:

- Nombre: `revision` y `produccion`.
- Imagen: Ubuntu Server 24.04. Tipo: `t3.micro`. Par de claves: `vockey`.
- Grupo de seguridad `entornos-citas`: entrada por el puerto 22 (SSH) y el 80 (HTTP) desde cualquier origen. Nada más.
- En *Advanced details*, campo *User data*, este script. Sustituid las tres partes en mayúsculas en cada instancia (el nombre del entorno y el contenido de los ficheros `.pub`):

```bash
#!/bin/bash
set -e
hostnamectl set-hostname NOMBRE_ENTORNO
apt-get update
apt-get install -y docker.io
systemctl enable --now docker

useradd -m -s /bin/bash -G sudo administrador
useradd -m -s /bin/bash -G docker despliegue
echo "administrador ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/administrador
chmod 440 /etc/sudoers.d/administrador

mkdir -p /home/administrador/.ssh /home/despliegue/.ssh
echo "CLAVE_PUBLICA_ADMINISTRADOR" > /home/administrador/.ssh/authorized_keys
echo "CLAVE_PUBLICA_DESPLIEGUE_DEL_ENTORNO" > /home/despliegue/.ssh/authorized_keys
for u in administrador despliegue; do
  chmod 700 /home/$u/.ssh
  chmod 600 /home/$u/.ssh/authorized_keys
  chown -R $u:$u /home/$u/.ssh
done

cat > /etc/ssh/sshd_config.d/10-entornos.conf <<'FIN'
PermitRootLogin no
PasswordAuthentication no
AllowUsers administrador despliegue ubuntu
FIN
systemctl restart ssh
```

- Asignad una IP elástica a cada instancia, para que la dirección no cambie entre sesiones.

Guardad también el script en el repositorio, como `infra/arranque.sh`, con las partes en mayúsculas sin rellenar. Cómo se prepara un servidor es código, y tiene que estar versionado igual que la API.

## 3. Comprobar los perfiles

En cada servidor, comprobad y anotad el resultado:

```bash
ssh -i ~/.ssh/administrador administrador@IP 'sudo whoami'
ssh -i ~/.ssh/despliegue_revision despliegue@IP 'docker ps'
ssh -i ~/.ssh/despliegue_revision despliegue@IP 'sudo whoami'
ssh -o PubkeyAuthentication=no administrador@IP
ssh -i ~/.ssh/despliegue_revision despliegue@IP_DE_PRODUCCION
```

Las dos primeras deben funcionar y las tres últimas, fallar. Si algo no va, el registro del script está en `/var/log/cloud-init-output.log`.

## 4. Entornos en GitHub

En `api-citas`, *Settings* > *Environments*:

| | `revision` | `produccion` |
|---|---|---|
| Aprobación antes de desplegar | No | Sí, el equipo `operaciones`, sin poder aprobarse a uno mismo |
| Ramas que pueden desplegar | Cualquiera | Solo `main` |
| Variable `HOST` | IP elástica de revisión | IP elástica de producción |
| Variable `SSH_USER` | `despliegue` | `despliegue` |
| Secreto `SSH_KEY` | Clave privada `despliegue_revision` | Clave privada `despliegue_produccion` |

## 5. Flujo que comprueba el acceso

Por pull request, añadid `.github/workflows/acceso.yml`:

```yaml
name: Comprobar acceso a los entornos
on: workflow_dispatch

jobs:
  acceso:
    strategy:
      matrix:
        entorno: [revision, produccion]
    runs-on: ubuntu-latest
    environment: ${{ matrix.entorno }}
    steps:
      - name: Preparar la clave
        run: |
          mkdir -p ~/.ssh
          echo "${{ secrets.SSH_KEY }}" > ~/.ssh/id_ed25519
          chmod 600 ~/.ssh/id_ed25519
          ssh-keyscan -H ${{ vars.HOST }} >> ~/.ssh/known_hosts
      - name: Conectar
        run: ssh ${{ vars.SSH_USER }}@${{ vars.HOST }} 'hostname && docker ps'
```

Lanzadlo desde *Actions* > *Run workflow*. El trabajo de producción se queda esperando hasta que lo aprueba alguien de `operaciones`.

<div class="ampliacion">

## Ampliación

1. Rotad la clave de despliegue de revisión: generad una nueva, cambiadla en el servidor y en el secreto de GitHub, y comprobad que la antigua ya no entra y que el flujo sigue funcionando.
2. Revisad quién ha entrado en cada servidor y desde dónde:

```bash
sudo journalctl -u ssh --since today | grep Accepted
```

3. Comprobad que las actualizaciones de seguridad automáticas están activas (`unattended-upgrades`) y explicad por qué importan en un servidor de producción.
4. Fijad la huella de cada servidor: guardad la salida de `ssh-keyscan` en una variable `SSH_KNOWN_HOSTS` de su entorno y usadla en el flujo en lugar de lanzar `ssh-keyscan` en cada ejecución. ¿Qué ataque evita?

</div>

## Entrega

- Tabla con el resultado de las cinco comprobaciones de cada servidor.
- Captura de la configuración de los dos entornos (sin mostrar el secreto).
- Captura del flujo esperando la aprobación de producción y del resultado final.
- Respuesta: ¿por qué cada entorno tiene su propia clave de despliegue? ¿Qué pasaría si alguien robara la de revisión?
