<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 7. Automatización de contenedores</span></div>

<p class="etiqueta">Actividad 3</p>

# Verificar los flujos de mantenimiento y documentar el despliegue

<p class="criterios">Criterios de evaluación: c, f</p>

Un flujo automático que nadie comprueba acaba fallando sin que nadie se entere. En la primera parte demostráis que el mantenimiento hace exactamente lo que promete. En la segunda dejáis escrito en el repositorio cómo se despliega la API y cómo se usa su imagen, para que cualquiera del equipo pueda hacerlo sin preguntar.

## 1. Verificar el mantenimiento

Cread `verificar.yml`, un playbook que no cambia nada y solo comprueba con `ansible.builtin.assert`:

| Comprobación | Resultado esperado |
|---|---|
| Servicio de Docker | Activo y habilitado |
| `unattended-upgrades` | Instalado y activo |
| Imágenes de Docker sin usar | Ninguna |
| Registros del sistema | Ocupan menos de 200 MB |
| Espacio libre en `/` | Más del 20 % |
| Paquetes pendientes de actualizar | Ninguno |

Cada comprobación, cuando falla, tiene que decir claramente qué ha fallado (`fail_msg`).

Después:

1. Ensuciad revisión a propósito: descargad imágenes sin usar y dejad un paquete sin actualizar (`sudo apt-mark hold htop` y volved a quitarlo al terminar).
2. Ejecutad `verificar.yml`: tiene que fallar.
3. Lanzad el mantenimiento y volved a verificar: tiene que pasar.
4. Lanzad el mantenimiento dos veces seguidas. En la segunda, ¿qué tareas salen como `changed`? Un flujo bien hecho debería cambiar lo mínimo la segunda vez.

Añadid `verificar.yml` como último paso del flujo de mantenimiento.

## 2. Documentar

En una carpeta `docs/` del repositorio:

**`docs/despliegue.md`**, para alguien que llega nuevo al equipo:

- Qué entornos hay y en qué se diferencian.
- Cómo llega un cambio desde la pull request hasta producción, paso a paso, y quién aprueba qué.
- Cómo se cambia la infraestructura y cómo se lanza el mantenimiento.
- Qué hacer si un despliegue falla y cómo volver a la versión anterior.

**`docs/imagen.md`**, para quien quiera usar la imagen:

- Dónde está publicada y cómo se elige la versión.
- Puertos, variables de entorno y ruta de comprobación de salud.
- Con qué usuario se ejecuta y qué límites tiene en cada entorno.
- Un ejemplo de `docker run` completo.

Añadid también al `Dockerfile` las etiquetas estándar de las imágenes (`org.opencontainers.image.source`, `org.opencontainers.image.description`, `org.opencontainers.image.version`) y comprobadlas con `docker inspect` en la imagen publicada.

<div class="ampliacion">

## Ampliación

1. Dibujad en `docs/despliegue.md` el recorrido completo con un diagrama en Mermaid, que GitHub muestra como imagen.
2. Pasad un linter de Markdown sobre `docs/` dentro del flujo de validación.
3. Pedid a vuestro compañero revisor que despliegue vuestra API en sus servidores siguiendo solo vuestra documentación y anotad dónde se atasca.

</div>

## Entrega

- `verificar.yml` y captura de la verificación fallando y pasando.
- Respuesta a la pregunta del punto 4.
- Enlace a `docs/despliegue.md` y `docs/imagen.md`.
- Captura de `docker inspect` con las etiquetas de la imagen.
