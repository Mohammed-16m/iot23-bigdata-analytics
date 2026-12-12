
import os
from neo4j import GraphDatabase


def create_driver():
    """Créer une connexion au serveur Neo4j."""

    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    username = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD")

    if not password:
        raise ValueError("La variable NEO4J_PASSWORD n'est pas définie.")

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password)
    )

    return driver


def verify_connection():
    """Vérifier que le serveur Neo4j est accessible."""

    driver = create_driver()

    try:
        driver.verify_connectivity()
        print("Connexion à Neo4j réussie !")
    finally:
        driver.close()
