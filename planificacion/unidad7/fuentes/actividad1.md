<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 1</p>

# Instalar el software de los servidores con Ansible

<p class="criterios">Criterios de evaluación: a</p>

Terraform crea los servidores, pero lo que se instala dentro no debería depender de un script que solo se ejecuta en el primer arranque. Con Ansible se describe cómo tiene que quedar cada servidor y se aplica las veces que haga falta, desde el portátil y por SSH.

## 1. Instalar Ansible

En el portátil:

```bash
sudo apt install ansible
ansible --version
```

## 2. El proyecto

Dentro de `api-citas`, en una carpeta `ansible/`:

```text
ansible/
├── ansible.cfg
├── inventario.ini
├── requirements.yml
├── group_vars/
│   ├── revision.yml
│   └── produccion.yml
└── instalar.yml
```

`ansible.cfg`:

```ini
[defaults]
inventory = inventario.ini
remote_user = administrador
private_key_file = ~/.ssh/administrador
```

`inventario.ini`, con las IP que da Terraform:

```ini
[revision]
citas-revision ansible_host=IP_REVISION

[produccion]
citas-produccion ansible_host=IP_PRODUCCION
```

`requirements.yml`, las colecciones de Ansible que necesita el proyecto:

```yaml
collections:
  - name: community.docker
  - name: community.general
```

```bash
ansible-galaxy collection install -r requirements.yml
ansible all -m ping
```

## 3. El playbook de instalación

`instalar.yml` tiene que dejar cada servidor así:

- Lista de paquetes actualizada e instalados `docker.io`, `python3-docker`, `unattended-upgrades`, `chrony` y `htop`.
- Servicio de Docker arrancado y habilitado al inicio.
- Zona horaria `Europe/Madrid`.
- En producción, además, `fail2ban` (en revisión no).

Los paquetes van en una lista en `group_vars`, no escritos en el playbook. Módulos que necesitáis: `ansible.builtin.apt`, `ansible.builtin.service` y `community.general.timezone`. Las tareas que necesitan root llevan `become: true`.

## 4. Comprobarlo

1. Ejecutad `ansible-playbook instalar.yml` y anotad cuántas tareas salen como `changed`.
2. Volved a ejecutarlo. ¿Cuántas salen ahora como `changed`? ¿Por qué?
3. Entrad en un servidor, desinstalad `htop` a mano y lanzad el playbook otra vez. ¿Qué hace?
4. Comprobad con `ansible revision -a "docker --version"` que Docker está instalado sin entrar por SSH.

<div class="ampliacion">

## Ampliación

1. Generad el inventario automáticamente a partir de la salida de Terraform, con un pequeño script que lea `terraform output -raw ip` de cada espacio de trabajo.
2. Usad `ansible-inventory --graph` y explicad qué grupos ve Ansible.
3. Ejecutad el playbook con `--check --diff` después de cambiar algo en `group_vars` y explicad qué muestra antes de tocar nada.

</div>

## Entrega

- Carpeta `ansible/` subida por pull request.
- Captura de las dos ejecuciones del playbook, con el resumen final.
- Respuestas a las preguntas del apartado 4.
