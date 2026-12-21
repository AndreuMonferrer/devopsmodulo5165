<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Material del profesor</p>

# Guía de la unidad 7

## Cómo encaja

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas (máximo 30 min) y Actividad 1. Instalar el software de los servidores con Ansible | a |
| 2 | Actividad 2. Automatizar el mantenimiento de los servidores con roles de Ansible | b |
| 3 | Actividad 3. Verificar los flujos de mantenimiento y documentar el despliegue | c, f |
| 4 | Actividad 4. Desplegar los contenedores con límites de seguridad y consumo | d |
| 5 | Actividad 5. Monitorizar los servidores y planificar la capacidad | e |
| 6 | Actividad 6. Reaccionar automáticamente ante errores | g |
| 7 | Examen práctico de la unidad 7 | Todos |

Se trabaja sobre el mismo repositorio y los mismos servidores de las unidades 5 y 6. Ansible se ejecuta desde el portátil (y en las actividades 2 y 4, también desde GitHub Actions) contra los servidores de AWS por SSH.

Qué no repite de Mantenimiento del sistema de contenedores: allí aplican parches y analizan el sistema ya desplegado. Aquí lo importante es convertir ese trabajo en flujos automáticos y comprobables con gestión de la configuración.

## Antes de la primera sesión

- Comprobad que en los portátiles se instala Ansible con `apt` (hace falta `sudo`: si el alumnado no lo tiene, instaladlo vosotros antes) y que la red deja descargar las colecciones de Ansible Galaxy.
- `ansible --version` debe mostrar `ansible-core` 2.16 o posterior, que es lo que trae Ubuntu 24.04. Con una versión más antigua, las colecciones actuales no se instalan: en ese caso, usad el PPA oficial (`ppa:ansible/ansible`).
- En GitHub Actions, Ansible se instala con `pipx install --include-deps ansible`, que ya viene en los runners de Ubuntu.
- El paquete `ansible` de Ubuntu ya trae las colecciones `community.docker` y `community.general`. El `requirements.yml` sirve para fijar en el proyecto lo que necesita, que es lo que pide el criterio a.

## Actividad 1

- La segunda ejecución del playbook debe salir sin cambios (o casi): es la idempotencia, la idea clave de Ansible.
- Al desinstalar `htop` a mano, el playbook lo vuelve a instalar: Ansible describe un estado, no una lista de órdenes.
- `fail2ban` solo en producción sirve para practicar variables por grupo. Se configura en la actividad 6.

## Actividad 2

- En el Learner Lab los servidores están parados fuera de clase, así que la ejecución programada del domingo fallará. Se explica en el enunciado. En la actividad 6 esos fallos sirven para probar los avisos.
- `serial: 1` en producción es la forma de que el mantenimiento nunca deje sin servicio todos los servidores a la vez. Con un solo servidor por entorno no se nota, pero hay que explicarlo.
- La clave del administrador va en un secreto de entorno, no del repositorio, para que la de producción solo se use tras la aprobación.

## Actividad 3

- `apt-mark hold` impide que un paquete se actualice. Sirve para que la verificación falle a propósito. Hay que deshacerlo con `apt-mark unhold`.
- La documentación (criterio f) es evidencia de evaluación: conviene revisarla con el mismo cuidado que el código.

## Actividad 4

- El despliegue lo hace el usuario `despliegue`, sin `sudo`, porque le basta con el grupo `docker`. Así se mantiene el mínimo privilegio de la unidad 5.
- `wget` viene en las imágenes `alpine`. Si se cambia la imagen base a una que no lo tenga, la comprobación de salud fallará.
- Matar el proceso desde el servidor con `kill -9` simula una caída: Docker lo vuelve a arrancar por la política de reinicio. Si se para con `docker stop`, no lo arranca, porque lo considera una parada voluntaria. Es la diferencia que se usa en la actividad 6.
- Docker no reinicia los contenedores que están `unhealthy`. Solo los que terminan. Es la pregunta de la ampliación.

## Actividad 5

- El servidor de monitorización es una tercera instancia (`t3.small`). Con las de la API son tres máquinas por alumno: sigue dentro del presupuesto del Learner Lab, pero hay que destruirlas al acabar.
- Los puertos de métricas (9100 y 8080) solo se abren a la red interna de la VPC por defecto (`172.31.0.0/16`). Si alguien los abre a Internet, cualquiera puede ver los datos de los servidores.
- Los paneles 1860 y 14282 se importan por número desde Grafana y necesitan Internet en el servidor.
- Versiones fijadas a diciembre de 2026: Prometheus v3.17.0, node-exporter v1.13.1, cAdvisor 0.61.1 y Grafana 13.4.0. cAdvisor ya no se publica en `gcr.io/cadvisor/cadvisor` desde la 0.53: la imagen está en `ghcr.io/google/cadvisor`, sin la `v` en la etiqueta.
- `williamyeh/hey` es una imagen antigua pero funciona. Si no se descarga, `ab` (paquete `apache2-utils`) sirve igual.
- El cálculo del plan de capacidad lleva crecimiento compuesto: con un 20 % al mes, el uso se multiplica por 1,2 cada mes.

## Actividad 6

- `workflow_run` solo funciona si el fichero `avisos.yml` está en la rama principal.
- Toda el aula sale con la misma IP pública: con `fail2ban` activo, un bloqueo deja a toda la clase sin acceso a ese servidor durante el tiempo de bloqueo. Por eso en la práctica son dos minutos.
- `webhook.site` es público y temporal: vale para probar, no para datos reales.
- Si la alerta del contenedor no salta, lo habitual es que no esté configurado que *No data* cuente como alerta.

## Pendiente

- Diapositivas de las sesiones 1 (Ansible), 4 (seguridad y límites de contenedores) y 5 (monitorización), como máximo 30 minutos cada una.
- Examen práctico de la unidad 7.
