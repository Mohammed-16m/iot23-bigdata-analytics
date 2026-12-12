
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "iot23"

def get_database():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("Connexion MongoDB réussie !")
        return client[DATABASE_NAME]
    except Exception as error:
        print(f"Erreur de connexion MongoDB : {error}")
        return None
