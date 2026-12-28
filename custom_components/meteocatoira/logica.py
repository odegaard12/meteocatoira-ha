"""Lógica pura, sin Home Assistant, para poder probarla aparte (tests/)."""

# cielo de la web -> condición de Home Assistant
_CIELO = {"tormenta": "lightning-rainy", "lluvia": "rainy", "niebla": "fog", "nubes": "cloudy"}

# icono de mañana en la web -> condición de Home Assistant
_MANANA = {"sun": "sunny", "cloudy": "partlycloudy", "cloud": "cloudy",
           "cloud-rain": "rainy", "cloud-lightning": "lightning-rainy"}


def condicion_manana(icono):
    """None si la web no manda el icono o manda uno que no conocemos."""
    return _MANANA.get(icono) if isinstance(icono, str) else None


def condicion(cielo, noche):
    if cielo == "despejado":
        return "clear-night" if noche else "sunny"
    return _CIELO.get(cielo)


def edad_al_leer(datos, cabecera_age=None):
    """Segundos de antigüedad de la lectura de la estación en el momento de pedirla.

    edad_seg la calcula el servidor; si Cloudflare sirve una copia en caché,
    esa edad ya venía vieja: la cabecera Age dice cuánto. None = el servidor no la dio.
    """
    edad = datos.get("edad_seg")
    if not isinstance(edad, (int, float)) or isinstance(edad, bool):
        return None
    try:
        extra = max(0, int(cabecera_age or 0))
    except (TypeError, ValueError):
        extra = 0
    return max(0, int(edad)) + extra


def en_directo(edad, max_seg):
    """None (no sabemos) cuenta como en directo: el servidor ya filtra lo que no tiene lectura."""
    return edad is None or edad <= max_seg


def valor(datos, ruta):
    """Número o texto de datos[ruta...]; None si falta o no es válido (NaN, vacío...)."""
    for k in ruta:
        if not isinstance(datos, dict):
            return None
        datos = datos.get(k)
    if isinstance(datos, bool) or datos is None:
        return None
    if isinstance(datos, (int, float)):
        return None if datos != datos else datos   # NaN
    if isinstance(datos, str) and datos.strip():
        return datos
    return None
