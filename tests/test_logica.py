"""Casos de la estación: python -B tests/test_logica.py  (o pytest)."""
import importlib.util
import pathlib

_p = pathlib.Path(__file__).parents[1] / "custom_components/meteocatoira/logica.py"
_s = importlib.util.spec_from_file_location("logica", _p)
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

MAX = 30 * 60


def test_estacion_normal():
    e = L.edad_al_leer({"edad_seg": 57})
    assert e == 57 and L.en_directo(e, MAX)


def test_estacion_deja_de_mandar_una_hora():
    # el servidor sigue contestando, pero con la misma lectura cada vez más vieja
    assert L.en_directo(L.edad_al_leer({"edad_seg": 20 * 60}), MAX)           # 20 min: aún vale
    assert not L.en_directo(L.edad_al_leer({"edad_seg": 3600}), MAX)           # 1 h: no disponible


def test_estacion_vuelve():
    assert L.en_directo(L.edad_al_leer({"edad_seg": 3600}), MAX) is False
    assert L.en_directo(L.edad_al_leer({"edad_seg": 40}), MAX) is True         # llega lectura nueva


def test_copia_en_cache_de_cloudflare():
    # la copia traía edad 10 s pero lleva 40 min guardada (cabecera Age)
    assert not L.en_directo(L.edad_al_leer({"edad_seg": 10}, "2400"), MAX)
    assert L.edad_al_leer({"edad_seg": 10}, "basura") == 10
    assert L.edad_al_leer({"edad_seg": 10}, None) == 10


def test_cielo_de_manana():
    assert L.condicion_manana("cloudy") == "partlycloudy"      # sol con nube
    assert L.condicion_manana("cloud-rain") == "rainy"
    assert L.condicion_manana(None) is None and L.condicion_manana("raro") is None and L.condicion_manana({}) is None


def test_sin_edad_no_se_apaga():
    assert L.edad_al_leer({}) is None and L.en_directo(None, MAX)
    assert L.edad_al_leer({"edad_seg": "x"}) is None
    assert L.edad_al_leer({"edad_seg": True}) is None


def test_valores():
    d = {"temp": 5.8, "hum": float("nan"), "manana": {"max": 15.0}, "viento_dir": "ESTE", "uv": None, "x": ""}
    assert L.valor(d, ("temp",)) == 5.8
    assert L.valor(d, ("hum",)) is None            # NaN
    assert L.valor(d, ("manana", "max")) == 15.0
    assert L.valor(d, ("manana", "min")) is None
    assert L.valor(d, ("viento_dir",)) == "ESTE"
    assert L.valor(d, ("uv",)) is None and L.valor(d, ("x",)) is None
    assert L.valor(d, ("nada", "mas")) is None


def test_condicion():
    assert L.condicion("despejado", False) == "sunny" and L.condicion("despejado", True) == "clear-night"
    assert L.condicion("lluvia", True) == "rainy" and L.condicion("tormenta", False) == "lightning-rainy"
    assert L.condicion("niebla", False) == "fog" and L.condicion("nubes", False) == "cloudy"
    assert L.condicion("raro", False) is None


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("todo bien")
