<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 5</p>

# Monitorizar los servidores y planificar la capacidad

<p class="criterios">Criterios de evaluación: e</p>

Para saber cuándo hará falta un servidor más grande hay que medir qué consume la API hoy y cuánto aguanta. Montáis la monitorización con Prometheus, que recoge las métricas, y Grafana, que las muestra, y con los datos escribís el plan de capacidad (*capacity plan*).

## 1. El servidor de monitorización

Con Terraform, en el espacio de trabajo `produccion`, añadid una instancia `citas-monitor` (`t3.small`) con su IP elástica y su grupo de seguridad: SSH (22) y Grafana (3000) desde cualquier origen.

En el grupo de seguridad de los servidores de la API, abrid los puertos de las métricas (9100 y 8080) solo para la red interna de AWS (`172.31.0.0/16`), nunca para Internet.

Añadid el grupo `[monitor]` al inventario de Ansible.

## 2. Los exportadores, en los servidores de la API

Rol `exportadores`, que arranca dos contenedores en revisión y producción:

| Contenedor | Imagen | Puerto | Qué mide |
|---|---|---|---|
| `node-exporter` | `prom/node-exporter:v1.13.1` | 9100 | CPU, memoria, disco y red del servidor |
| `cadvisor` | `ghcr.io/google/cadvisor:0.61.1` | 8080 | Consumo de cada contenedor |

Revisad en la documentación de cada imagen qué volúmenes de solo lectura necesita para ver el servidor desde dentro.

## 3. Prometheus y Grafana, en el servidor de monitorización

Rol `monitor`, con:

- Prometheus (`prom/prometheus:v3.17.0`) con un `prometheus.yml` generado desde una plantilla de Ansible. Los destinos salen del inventario, con las IP privadas de los servidores:

```yaml
scrape_configs:
  - job_name: servidores
    static_configs:
      - targets:
{% for h in groups['revision'] + groups['produccion'] %}
          - "{{ hostvars[h].ansible_default_ipv4.address }}:9100"
{% endfor %}
```

  y otro trabajo igual con el puerto 8080 para cAdvisor.
- Grafana (`grafana/grafana:13.4.0`) con la contraseña del administrador en una variable cifrada con `ansible-vault`, nunca en claro.

En Grafana, añadid Prometheus como fuente de datos (`http://IP_PRIVADA_MONITOR:9090`) e importad los paneles 1860 (servidores) y 14282 (contenedores).

## 4. Medir

1. Anotad el consumo en reposo de la API en producción: CPU y memoria del contenedor.
2. Generad carga contra producción desde el portátil durante dos minutos y mirad los paneles mientras tanto:

```bash
docker run --rm williamyeh/hey -z 2m -c 20 http://IP_PRODUCCION/citas
```

3. Repetidlo con 50 y con 100 conexiones a la vez. Anotad para cada prueba las peticiones por segundo, el tiempo de respuesta y la CPU del contenedor.

## 5. El plan de capacidad

Escribid `docs/capacity-plan.md` con estos datos de partida: hoy la API recibe 5 peticiones por segundo en hora punta y el uso crece un 20 % cada mes.

- Consumo actual y consumo bajo carga, con capturas de Grafana.
- Cuántas peticiones por segundo aguanta el contenedor con sus límites antes de que el tiempo de respuesta se dispare.
- En cuántos meses se llegaría a ese límite.
- Qué haríais antes de llegar: subir los límites, cambiar el tipo de instancia o poner más servidores, y a partir de qué valor de qué métrica lo haríais.

<div class="ampliacion">

## Ampliación

1. Cread vuestro propio panel en Grafana con solo cuatro gráficas: peticiones, CPU y memoria del contenedor, y memoria libre del servidor.
2. Repetid la prueba de carga en revisión, con límites más bajos, y comparad los resultados.
3. Calculad con una consulta de Prometheus (`predict_linear`) cuándo se llenaría el disco de producción al ritmo actual.

</div>

## Entrega

- Roles `exportadores` y `monitor`, y los cambios de Terraform.
- Captura de los dos paneles de Grafana con datos de los dos entornos.
- Tabla con los resultados de las tres pruebas de carga.
- `docs/capacity-plan.md`.
