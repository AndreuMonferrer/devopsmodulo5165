<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 2</p>

# Automatizar el mantenimiento de los servidores con roles de Ansible

<p class="criterios">Criterios de evaluación: b</p>

Un servidor en producción hay que mantenerlo cada semana: actualizar paquetes, limpiar imágenes viejas, vaciar registros y reiniciar si una actualización lo pide. Hecho a mano se olvida o se hace distinto cada vez. Aquí lo convertís en un flujo de mantenimiento repetible.

## 1. Pasar a roles

Cread dos roles:

```bash
cd ansible
ansible-galaxy role init roles/base
ansible-galaxy role init roles/mantenimiento
```

- `base`: lo que hacía `instalar.yml` en la actividad 1. El playbook `instalar.yml` queda solo con la llamada al rol.
- `mantenimiento`: las tareas del apartado 2.

## 2. Tareas de mantenimiento

El rol `mantenimiento` tiene que:

1. Actualizar todos los paquetes (`apt` con `upgrade: dist`) y quitar los que ya no se usan (`autoremove`).
2. Borrar las imágenes de Docker que no usa ningún contenedor (`community.docker.docker_prune`).
3. Dejar solo los registros del sistema de los últimos 7 días (`journalctl --vacuum-time=7d`).
4. Comprobar si existe `/var/run/reboot-required` y, si existe, reiniciar el servidor (`ansible.builtin.reboot`) y esperar a que vuelva.
5. Al final, mostrar el espacio libre en disco.

Cread `mantenimiento.yml` que aplique el rol con esta condición: en producción los servidores se mantienen de uno en uno (`serial: 1`), para que nunca caigan todos a la vez.

## 3. Lanzarlo de forma programada

Cread `.github/workflows/mantenimiento.yml`:

- Se lanza cada domingo a las 3:00 (`schedule` con `cron: "0 2 * * 0"`, que es hora UTC) y también a mano (`workflow_dispatch`).
- Instala Ansible (`pipx install --include-deps ansible`) y las colecciones de `requirements.yml`, prepara la clave del administrador y ejecuta `mantenimiento.yml`.
- Primero revisión y después producción, con `environment` para que producción necesite aprobación.
- La clave privada del administrador va en un secreto `SSH_KEY_ADMIN` de cada entorno.

En el Learner Lab los servidores están parados fuera de clase, así que la ejecución del domingo fallará. En una empresa funcionaría tal cual. Para la práctica, lanzadlo a mano.

## 4. Comprobarlo

1. Descargad en revisión dos imágenes que no se usen (`docker pull alpine`, `docker pull nginx`) y lanzad el flujo a mano. Comprobad que desaparecen.
2. Mirad en el resumen de la ejecución si algún servidor se ha reiniciado.
3. ¿Por qué el mantenimiento se programa de madrugada y en domingo? ¿Qué riesgo tiene `upgrade: dist` en producción?

<div class="ampliacion">

## Ampliación

1. Añadid al mantenimiento una copia de seguridad de `/etc` comprimida que se suba al bucket de copias del entorno creado con Terraform.
2. Haced que el rol no reinicie nunca producción por su cuenta: que avise en el resumen y que el reinicio se lance aparte, a mano.
3. Usad etiquetas (`tags`) para poder lanzar solo la limpieza de Docker sin el resto del mantenimiento.

</div>

## Entrega

- Roles `base` y `mantenimiento`, `mantenimiento.yml` y el flujo programado.
- Captura de la ejecución del flujo en los dos entornos.
- Captura de las imágenes antes y después.
- Respuestas a las preguntas del apartado 4.
