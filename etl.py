"""
ETL script — Proyecto Final
Paso actual: solo EXTRACT.
Descarga los datos crudos desde el Banco Mundial y la WHO GHO,
y los guarda en archivos JSON locales sin transformar.
"""

import json
import os

import requests

RAW_DIR = "raw_data"
REQUEST_TIMEOUT = 60

WORLD_BANK_INDICATORS = {
    "gdp_usd": "NY.GDP.MKTP.CD",
    "population": "SP.POP.TOTL",
    "gov_health_exp_pct_gdp": "SH.XPD.GHED.GD.ZS",
    "health_exp_per_capita_usd": "SH.XPD.CHEX.PC.CD",
}

# WHO Global Health Observatory — Incidencia de tuberculosis (por 100,000 hab.)
WHO_INDICATOR = "MDG_0000000020"

# Metodo que se encarga de obtener los datos de la API del banco mundial
def fetch_world_bank(indicator: str) -> list:
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
    params = {"format": "json", "per_page": 20000}
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()

# Metodo que se encarga de obtener los datos de la WHO es una api gratuita que nos permite traer datos de otras enfemadades no solo COVID-190
def fetch_who(indicator: str) -> dict:
    url = f"https://ghoapi.azureedge.net/api/{indicator}"
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


def save_raw(data, filename: str) -> str:
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def main() -> None:
    print("Descargando datos del Banco Mundial...")
    for field, indicator in WORLD_BANK_INDICATORS.items():
        data = fetch_world_bank(indicator)
        # data[1] son los registros; data[0] es la metadata
        records = data[1] if isinstance(data, list) and len(data) > 1 else []
        path = save_raw(data, f"worldbank_{field}.json")
        print(f"  - {field}: {len(records)} registros -> {path}")

    print("Descargando datos de la WHO GHO...")
    who_data = fetch_who(WHO_INDICATOR)
    who_records = who_data.get("value", [])
    path = save_raw(who_data, f"who_{WHO_INDICATOR}.json")
    print(f"  - {WHO_INDICATOR}: {len(who_records)} registros -> {path}")

    print("Listo. Datos crudos guardados en la carpeta:", RAW_DIR)


if __name__ == "__main__":
    main()
