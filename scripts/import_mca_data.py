import csv
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"

client = MongoClient(MONGO_URI)

db = client["TrustEngine"]

collection = db["mca_companies"]


def import_csv():

    with open("data/registered_companies.csv", encoding="utf8") as f:

        reader = csv.DictReader(f)

        batch = []

        for row in reader:

            doc = {
                "cin": row.get("CIN"),
                "company_name": row.get("Company Name"),
                "status": row.get("Company Status"),
                "incorporation_date": row.get("Registration Date"),
                "roc": row.get("ROC")
            }

            batch.append(doc)

            if len(batch) == 1000:
                collection.insert_many(batch)
                batch = []

        if batch:
            collection.insert_many(batch)

    print("MCA dataset imported successfully")


if __name__ == "__main__":
    import_csv()