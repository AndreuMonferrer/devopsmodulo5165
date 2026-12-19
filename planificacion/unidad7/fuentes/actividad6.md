<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 6</p>

# Reaccionar automáticamente ante errores

<p class="criterios">Criterios de evaluación: g</p>

Cuando algo falla, lo peor es enterarse tarde. En esta actividad cada tipo de error dispara una acción sin que nadie tenga que estar mirando: un trabajo que falla, un acceso sospechoso y un contenedor que deja de funcionar.

## 1. Trabajos que fallan

Cread `.github/workflows/avisos.yml`. Se lanza cuando termina cualquiera de los flujos `Publicar y desplegar`, `Infraestructura` o `Mantenimiento` y, si ha fallado, abre una incidencia (*issue*) en el repositorio:

```yaml
name: Avisos
on:
  workflow_run:
    workflows: ["Publicar y desplegar", "Infraestructura", "Mantenimiento"]
    types: [completed]

permissions:
  issues: write

jobs:
  avisar:
    if: github.event.workflow_run.conclusion == 'failure'
    runs-on: ubuntu-latest
    steps:
      - env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          gh issue create --repo ${{ github.repository }} \
            --title "Ha fallado: ${{ github.event.workflow_run.name }}" \
            --body "Ejecución: ${{ github.event.workflow_run.html_url }}" \
            --label fallo
```

Cread antes la etiqueta `fallo` en el repositorio. Para probarlo, lanzad el mantenimiento con los servidores parados.

## 2. Accesos fallidos

En producción, configurad `fail2ban` con Ansible (plantilla de `/etc/fail2ban/jail.local`) para que bloquee una IP que falle tres veces el acceso por SSH en diez minutos. Para la prueba, bloqueo de dos minutos:

```ini
[sshd]
enabled = true
maxretry = 3
findtime = 10m
bantime = 2m
```

Probadlo intentando entrar cuatro veces con un usuario que no existe. Al quinto intento la conexión no debe ni responder. Pasados los dos minutos, entrad como administrador y mirad el registro con `sudo fail2ban-client status sshd`.

Toda el aula sale a Internet con la misma IP: mientras dure el bloqueo, nadie de clase podrá entrar en ese servidor.

## 3. Un contenedor que se para

En Grafana, cread una regla de alerta que salte cuando el contenedor `api-citas` de cualquier entorno lleve más de un minuto sin dar señales:

```text
time() - container_last_seen{name="api-citas"} > 60
```

En la regla, el estado sin datos (*No data*) tiene que contar como alerta: cuando el contenedor desaparece, deja de haber métricas suyas.

Y otra cuando su memoria pase del 80 % del límite:

```text
container_memory_usage_bytes{name="api-citas"}
  / container_spec_memory_limit_bytes{name="api-citas"} > 0.8
```

Como punto de contacto, usad un webhook de prueba: entrad en `webhook.site`, copiad vuestra dirección y ponedla en Grafana (*Alerting* > *Contact points*).

Probadlo en revisión con `docker stop api-citas`. Como lo habéis parado a mano, Docker no lo vuelve a arrancar. Esperad el aviso en `webhook.site` y arrancadlo de nuevo.

## 4. Resumen

Completad esta tabla con lo que habéis montado en toda la unidad:

| Evento | Quién lo detecta | Qué acción se dispara | Dónde se ve |
|---|---|---|---|
| Falla un flujo de GitHub | | | |
| Tres accesos SSH fallidos | | | |
| El proceso de la API muere | | | |
| La API deja de responder | | | |
| El contenedor se para | | | |
| La memoria pasa del 80 % | | | |

<div class="ampliacion">

## Ampliación

1. Haced que la incidencia se cierre sola cuando el mismo flujo vuelva a terminar bien.
2. Cambiad el punto de contacto de Grafana por un canal de Discord o Telegram.
3. Añadid la regla de Grafana que avise cuando el disco de un servidor pase del 85 %.

</div>

## Entrega

- `avisos.yml` y captura de una incidencia creada por un fallo.
- Plantilla de `fail2ban` y captura de `fail2ban-client status sshd` con la IP bloqueada.
- Captura de las reglas de alerta y del aviso recibido en `webhook.site`.
- Tabla del apartado 4.
