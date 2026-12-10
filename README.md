# MeteoCatoira para Home Assistant

La estación meteorológica de **Catoira (Pontevedra)** como dispositivo de Home Assistant: temperatura, viento, lluvia, UV, previsión de mañana, la webcam y una tarjeta de tiempo lista para usar.

- **Sin cuenta, sin claves, sin YAML.** Se añade desde la interfaz en 20 segundos.
- **Solo lectura.** Pide datos públicos a `https://meteocatoira.es/api/widget`; no envía nada tuyo.
- **Aguanta los fallos.** Si la estación deja de mandar datos, sus sensores pasan a «no disponible» en lugar de enseñarte una cifra vieja como si fuera de ahora, y vuelven solos cuando llegan lecturas nuevas. [Detalle más abajo](#qué-pasa-si-algo-falla).

Datos de la estación de MeteoCatoira (meteocatoira.es), con la previsión propia **VIKINGO**.

---

## Instalar

### Home Assistant 2026.11 o posterior (Marketplace)

El Marketplace ya viene dentro de Home Assistant y sustituye a HACS.

1. **Ajustes → Marketplace**.
2. Arriba a la derecha, **Añadir desde enlace**.
3. En *Enlace de GitHub* escribe `odegaard12/meteocatoira-ha` y pulsa **Añadir**. La primera vez te pedirá conectar GitHub con un código que introduces en github.com; tu contraseña nunca pasa por Home Assistant.
4. Abre MeteoCatoira en el Marketplace e **instala**.
5. Reinicia Home Assistant si te lo pide.
6. **Ajustes → Dispositivos y servicios → Añadir integración → MeteoCatoira** y pulsa Enviar (la dirección ya viene puesta).

### Home Assistant anterior a 2026.11 (HACS)

HACS → ⋮ → **Repositorios personalizados** → `https://github.com/odegaard12/meteocatoira-ha` → tipo **Integración** → Añadir → Descargar → reiniciar. Después, añade la integración como en el paso 6.

### A mano

Copia la carpeta `custom_components/meteocatoira` a `/config/custom_components/`, reinicia y añade la integración.

---

## Qué trae

Todo cuelga de un único dispositivo, **MeteoCatoira**.

### Tarjeta de tiempo

`weather.meteocatoira` funciona con la tarjeta de tiempo normal de Home Assistant: condición (soleado, nublado, lluvia, niebla, tormenta, noche despejada), temperatura, sensación, humedad, viento, racha, índice UV y la previsión de mañana.

### Sensores

| Sensor | Unidad | Notas |
|---|---|---|
| Temperatura, Sensación térmica | °C | |
| Humedad | % | |
| Viento, Racha | km/h | |
| Dirección del viento | texto | NORTE, ESTE… |
| Racha máxima hoy | km/h | |
| Intensidad de lluvia | mm/h | |
| Lluvia hoy | mm | Se reinicia a medianoche; sirve para estadísticas |
| Índice UV | | |
| Tendencia en 1 hora | °C | Cuánto ha subido o bajado en la última hora |
| Máxima y Mínima **medidas** hoy | °C | Lo que ha medido la estación desde la medianoche |
| Máxima, Mínima, Lluvia y Probabilidad de lluvia **mañana** | °C, mm, % | Previsión combinada de varios modelos |
| VIKINGO máxima, mínima y probabilidad de lluvia **previstas** | °C, % | El modelo propio de MeteoCatoira. Es la previsión de hoy hasta las 17:30 y la de mañana después; el atributo `dia` dice cuál |
| **Última lectura** | fecha y hora | Diagnóstico: cuándo midió la estación por última vez |

### Estado de la estación

`binary_sensor.meteocatoira_estacion_en_directo` está **encendido** mientras la estación manda datos y **apagado** cuando lleva más del tiempo que elijas sin mandarlos. Sirve para automatizaciones y avisos.

### Webcam

`image.meteocatoira_webcam` es la foto de la cámara de Catoira, la misma del widget de la web.

---

## Tarjetas

Usan solo tarjetas que ya trae Home Assistant. Pega el contenido en **Editar panel → Añadir tarjeta → Manual**.

**Tiempo, lo más simple**

```yaml
type: weather-forecast
entity: weather.meteocatoira
forecast_type: daily
show_current: true
show_forecast: true
```

**Webcam con datos encima**

```yaml
type: picture-glance
title: Catoira ahora
entity: image.meteocatoira_webcam
camera_image: image.meteocatoira_webcam
entities:
  - entity: sensor.meteocatoira_temperatura
  - entity: sensor.meteocatoira_viento
  - entity: sensor.meteocatoira_lluvia_hoy
```

**Temperatura y viento en medidores**

```yaml
type: horizontal-stack
cards:
  - type: gauge
    entity: sensor.meteocatoira_temperatura
    name: Temperatura
    min: -5
    max: 40
    needle: true
  - type: gauge
    entity: sensor.meteocatoira_viento
    name: Viento
    min: 0
    max: 80
    needle: true
```

**Hoy y mañana**

```yaml
type: entities
title: MeteoCatoira
entities:
  - sensor.meteocatoira_maxima_medida_hoy
  - sensor.meteocatoira_minima_medida_hoy
  - sensor.meteocatoira_lluvia_hoy
  - type: section
    label: Mañana
  - sensor.meteocatoira_maxima_manana
  - sensor.meteocatoira_minima_manana
  - sensor.meteocatoira_lluvia_manana
  - sensor.meteocatoira_probabilidad_de_lluvia_manana
  - type: section
    label: Estación
  - binary_sensor.meteocatoira_estacion_en_directo
  - sensor.meteocatoira_ultima_lectura
```

> Los nombres exactos de las entidades pueden variar según el idioma de tu Home Assistant: búscalos en **Ajustes → Dispositivos y servicios → MeteoCatoira**.

---

## Qué pasa si algo falla

| Situación | Qué ves |
|---|---|
| **La estación deja de mandar datos** (apagón, wifi caído…) | La web sigue respondiendo, pero con la última lectura cada vez más vieja. Cuando pasa del límite (30 min por defecto), los sensores de medida, la tarjeta de tiempo y «Estación en directo» pasan a **no disponible / apagado**. La previsión de mañana y VIKINGO se mantienen, porque no dependen de la estación. |
| **La estación vuelve** tras una hora o un día | Todo vuelve a la vez en cuanto llega la primera lectura nueva. No hay que tocar nada ni reiniciar. |
| **Un dato concreto no llega** | Ese sensor muestra «desconocido» (por ejemplo, el UV de noche) y el resto sigue normal. No se inventa ningún valor. |
| **meteocatoira.es no responde** un rato corto | Se conserva el último dato mientras siga siendo válido (dentro del límite), sin parpadeos. Si dura más, pasan a no disponible. Al volver, se recupera solo. |
| **La web va con la caché de Cloudflare** | La integración suma la antigüedad que declara la caché a la de la lectura, así que un dato guardado no parece reciente. |
| **Falla la primera lectura al añadirla** | Home Assistant reintenta solo; no hace falta borrar nada. |

La antigüedad real de cada lectura la ves en el sensor **Última lectura**.

### Opciones

**Ajustes → Dispositivos y servicios → MeteoCatoira → Configurar**

- **Segundos entre lecturas**: de 60 a 3600 (por defecto 300). La web guarda los datos 60 s, así que pedir más a menudo no sirve de nada.
- **Minutos sin lectura de la estación**: de 5 a 720 (por defecto 30). Pasado ese tiempo, la estación se considera caída.

---

## Ideas de automatización

**Aviso si la estación lleva rato sin mandar datos**

```yaml
automation:
  - alias: Estación de Catoira sin datos
    trigger:
      - platform: state
        entity_id: binary_sensor.meteocatoira_estacion_en_directo
        to: "off"
        for: "00:10:00"
    action:
      - service: notify.notify
        data:
          message: "La estación de MeteoCatoira lleva un rato sin mandar datos."
```

**Aviso de helada**

```yaml
automation:
  - alias: Helada en Catoira
    trigger:
      - platform: numeric_state
        entity_id: sensor.meteocatoira_minima_manana
        below: 1
    action:
      - service: notify.notify
        data:
          message: "Mañana la mínima en Catoira será de {{ states('sensor.meteocatoira_minima_manana') }} °C."
```

---

## Privacidad y seguridad

- Solo hace peticiones `GET` a la dirección que configuras (por defecto, la API pública de MeteoCatoira). No lleva claves ni envía datos de tu Home Assistant.
- La integración nunca pide más de una vez por minuto.
- Código abierto y sin dependencias externas.

## Ayuda

- Para abrir un problema: [Issues](https://github.com/odegaard12/meteocatoira-ha/issues). Incluye la versión de Home Assistant y lo que aparece en **Ajustes → Sistema → Registros** al filtrar por `meteocatoira`.
- La previsión que publica la estación es solo para **mañana**. Si necesitas varios días, combina esta tarjeta con otra fuente de previsión.

## Licencia

MIT. Los datos pertenecen a MeteoCatoira (meteocatoira.es); su uso en tu casa es libre, pero si los publicas en otro sitio, cita la fuente.
