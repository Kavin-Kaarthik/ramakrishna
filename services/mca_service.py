import csv
import os

COMPANY_INDEX = {}


def load_mca_dataset():

    global COMPANY_INDEX

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, "data", "registered_companies.csv")

    print("Loading MCA dataset from:", csv_path)

    with open(csv_path, encoding="utf8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            # handle different dataset column formats
            name = (
                row.get("COMPANY_NAME")
                or row.get("Company Name")
                or row.get("CompanyName")
                or row.get("company_name")
                or ""
            ).strip().lower()

            if name:

                COMPANY_INDEX[name] = {
                    "cin": row.get("CORPORATE_IDENTIFICATION_NUMBER") or row.get("CIN") or row.get("cin"),
                    "status": row.get("COMPANY_STATUS") or row.get("Company Status") or row.get("CompanyStatus"),
                    "incorporation_date": row.get("DATE_OF_REGISTRATION") or row.get("Registration Date") or row.get("RegistrationDate"),
                    "roc": row.get("REGISTRAR_OF_COMPANIES") or row.get("ROC")
                }

    print(f"MCA dataset loaded: {len(COMPANY_INDEX)} companies")


def verify_company(company_name):

    company_name = company_name.lower()

    for name in COMPANY_INDEX:

        if company_name in name:

            data = COMPANY_INDEX[name]

            return {
                "exists": True,
                "cin": data["cin"],
                "status": data["status"],
                "incorporation_date": data["incorporation_date"],
                "roc": data["roc"]
            }

    return {"exists": False}