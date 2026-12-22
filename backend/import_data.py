import csv
import json
from pathlib import Path

from app.database import SessionLocal
from app.models import Restaurant, Dish


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"


def read_csv(filename):
    file_path = DATASET_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def to_bool(value):
    return str(value).strip().lower() == "true"


def parse_allergens(value):
    if not value:
        return []

    try:
        allergens = json.loads(value)
    except json.JSONDecodeError:
        allergens = value.split(",")

    result = []

    for item in allergens:
        for allergen in item.split(";"):
            allergen = allergen.strip()

            if allergen:
                result.append(allergen)

    return result


def import_data():
    db = SessionLocal()

    try:
        restaurants_data = read_csv("restaurants.csv")
        dishes_data = read_csv("dishes.csv")

        if db.query(Restaurant).count() > 0 or db.query(Dish).count() > 0:
            print("Data already exists. Import cancelled.")
            return

        restaurants = []

        for row in restaurants_data:
            restaurants.append(
                Restaurant(
                    id=row["id"],
                    name=row["name"],
                    city=row["city"],
                    cuisine=row["cuisine"],
                    description=row["description"],
                    lat=float(row["lat"]),
                    lng=float(row["lng"]),
                    rating=float(row["rating"]),
                    open_hours=row["open_hours"],
                    is_open=to_bool(row["is_open"]),
                    price_band=int(row["price_band"])
                )
            )

        db.add_all(restaurants)
        db.flush()

        dishes = []

        for row in dishes_data:
            dishes.append(
                Dish(
                    id=row["id"],
                    restaurant_id=row["restaurant_id"],
                    name=row["name"],
                    veg_type=row["veg_type"],
                    jain_friendly=to_bool(row["jain_friendly"]),
                    spice_level=int(row["spice_level"]),
                    allergens=parse_allergens(row["allergens"]),
                    price=float(row["price"]),
                    prep_minutes=int(row["prep_minutes"]),
                    rating=float(row["rating"])
                )
            )

        db.add_all(dishes)
        db.commit()

        print(f"Imported {len(restaurants)} restaurants.")
        print(f"Imported {len(dishes)} dishes.")

    except Exception as error:
        db.rollback()
        print("Import failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    import_data()