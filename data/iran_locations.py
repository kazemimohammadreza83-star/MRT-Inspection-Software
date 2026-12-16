
import json
from pathlib import Path


DATA_DIR = Path(__file__).parent

PROVINCES_FILE = DATA_DIR / "provinces.json"
CITIES_FILE = DATA_DIR / "cities-filtered.json"


def load_iran_locations():
    """
    Load Iranian provinces and cities from JSON files.
    """

    with open(PROVINCES_FILE, "r", encoding="utf-8") as file:
        provinces_data = json.load(file)

    with open(CITIES_FILE, "r", encoding="utf-8") as file:
        cities_data = json.load(file)

    provinces = {
        str(province["id"]): province["name"]
        for province in provinces_data
    }

    cities_by_province = {}

    for city in cities_data:
        province_id = str(city["province_id"])

        cities_by_province.setdefault(province_id, []).append(
            city["name"]
        )

    for province_id in cities_by_province:
        cities_by_province[province_id] = sorted(
            set(cities_by_province[province_id])
        )

    print("Province IDs:", list(provinces.keys())[:5])
    print("City data sample:", cities_data[:3])

    return provinces, cities_by_province
