from app.database import SessionLocal
from app.models import Dish


def fix_allergens():
    db = SessionLocal()

    try:
        dishes = db.query(Dish).all()
        updated_count = 0

        for dish in dishes:
            corrected = []

            for item in dish.allergens or []:
                for allergen in item.split(";"):
                    allergen = allergen.strip()

                    if allergen and allergen not in corrected:
                        corrected.append(allergen)

            if corrected != (dish.allergens or []):
                dish.allergens = corrected
                updated_count += 1

        db.commit()

        print(f"Total dishes checked: {len(dishes)}")
        print(f"Dishes corrected: {updated_count}")

    except Exception as error:
        db.rollback()
        print("Repair failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    fix_allergens()