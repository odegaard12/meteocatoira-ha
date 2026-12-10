# MeteoCatoira para Home Assistant

La estación meteorológica de Catoira (meteocatoira.es) como entidades de Home Assistant. Solo lectura, sin cuenta ni claves.

## Instalar (HACS)
1. HACS → menú ⋮ → **Repositorios personalizados** → pega la dirección de este repositorio, categoría **Integración**.
2. Descarga **MeteoCatoira** y reinicia Home Assistant.
3. Ajustes → Dispositivos y servicios → **Añadir integración** → MeteoCatoira → Enviar.

Crea un dispositivo con 12 entidades (temperatura, sensación, humedad, viento, racha, lluvia hoy, UV, máxima/mínima de hoy y de mañana, lluvia de mañana). Se actualiza cada 5 minutos.
