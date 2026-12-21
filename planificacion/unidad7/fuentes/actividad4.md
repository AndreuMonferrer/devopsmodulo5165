<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 4</p>

# Desplegar los contenedores con límites de seguridad y consumo

<p class="criterios">Criterios de evaluación: d</p>

Hasta ahora la API se arranca con un `docker run` escrito a mano en el flujo de despliegue. Aquí ese paso lo hace Ansible, y cada entorno ejecuta el contenedor con sus propias reglas: cuánta memoria y CPU puede usar, con qué usuario, qué puede tocar y qué pasa si se cae.

## 1. Las reglas de cada entorno

| Regla | Revisión | Producción |
|---|---|---|
| Memoria máxima | 128 MB | 256 MB |
| CPU máxima | 0,25 | 0,5 |
| Usuario | `node` | `node` |
| Sistema de ficheros | Solo lectura, con `/tmp` en memoria | Igual |
| Capacidades del núcleo | Ninguna | Ninguna |
| Escalar privilegios | Prohibido | Prohibido |
| Reinicio | Si se cae, siempre | Si se cae, siempre |
| Comprobación de salud | Cada 30 s a `/salud` | Cada 15 s a `/salud` |
| Registros | 10 MB como máximo | 50 MB como máximo |

Los valores van en `group_vars/revision.yml` y `group_vars/produccion.yml`.

## 2. El rol `app`

Cread el rol `app` y el playbook `app.yml`. El despliegue lo hace el usuario `despliegue`, no el administrador: en el playbook, `remote_user: despliegue` y sin `become`, porque le basta con estar en el grupo `docker`. La tarea principal usa `community.docker.docker_container`:

```yaml
- name: Ejecutar la API
  community.docker.docker_container:
    name: api-citas
    image: "{{ imagen }}"
    pull: true
    published_ports: ["80:3000"]
    memory: "{{ memoria }}"
    cpus: "{{ cpus }}"
    user: node
    read_only: true
    tmpfs: ["/tmp"]
    capabilities_drop: [ALL]
    security_opts: ["no-new-privileges:true"]
    restart_policy: unless-stopped
    healthcheck:
      test: ["CMD", "wget", "-q", "--spider", "http://localhost:3000/salud"]
      interval: "{{ intervalo_salud }}"
    log_driver: json-file
    log_options:
      max-size: "{{ tamano_registros }}"
```

La imagen se pasa al lanzarlo:

```bash
ansible-playbook app.yml -l revision --private-key ~/.ssh/despliegue_revision \
  -e imagen=ghcr.io/ORGANIZACION/api-citas:ETIQUETA
```

## 3. Comprobarlo

En cada servidor:

1. `docker inspect api-citas` y localizad los límites, el usuario y las opciones de seguridad.
2. `docker stats --no-stream`: ¿cuánta memoria usa la API y cuál es su límite?
3. `docker exec api-citas touch /app/prueba`: debe fallar. ¿Por qué?
4. Simulad que el proceso se cae de golpe y comprobad que Docker lo levanta solo:

```bash
sudo kill -9 $(docker inspect -f '{{.State.Pid}}' api-citas)
docker ps
```

5. Esperad un minuto y mirad el estado de salud con `docker ps` (`healthy`).

## 4. En el flujo de despliegue

Cambiad los trabajos `revision` y `produccion` del flujo `.github/workflows/desplegar.yml` de la unidad 5 para que, en lugar del `docker run` por SSH, instalen Ansible (`pipx install --include-deps ansible`) y lancen `app.yml` con la imagen recién publicada y la clave `SSH_KEY` de cada entorno, la misma que ya usaban. Desde ahora, las reglas del contenedor solo se cambian en `group_vars` y por pull request.

<div class="ampliacion">

## Ampliación

1. Bajad la memoria de revisión a 16 MB, desplegad y explicad qué pasa y cómo se ve (`docker inspect`, campo `OOMKilled`).
2. Haced que el despliegue espere a que el contenedor esté `healthy` antes de dar el trabajo por bueno.
3. Explicad la diferencia entre `restart: unless-stopped` y la comprobación de salud: ¿reinicia Docker un contenedor que está `unhealthy`?

</div>

## Entrega

- Rol `app`, `app.yml` y `group_vars` con las reglas de los dos entornos.
- Capturas de las cinco comprobaciones del apartado 3.
- Captura del flujo de despliegue funcionando con Ansible.
