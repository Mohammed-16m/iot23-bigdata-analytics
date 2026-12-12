
from src.neo4j.connection import create_driver


def create_constraints():
    """Créer les contraintes d'unicité du modèle Neo4j."""

    queries = [
        """
        CREATE CONSTRAINT ip_identity IF NOT EXISTS
        FOR (ip:IP)
        REQUIRE (ip.address, ip.capture_key) IS UNIQUE
        """,
        """
        CREATE CONSTRAINT communication_flow_key IF NOT EXISTS
        FOR (c:Communication)
        REQUIRE c.flow_key IS UNIQUE
        """
    ]

    driver = create_driver()

    try:
        with driver.session() as session:
            for query in queries:
                session.run(query).consume()

        print("Contraintes Neo4j vérifiées avec succès.")

    finally:
        driver.close()


def show_constraints():
    """Afficher les contraintes présentes dans Neo4j."""

    driver = create_driver()

    try:
        with driver.session() as session:
            result = session.run("SHOW CONSTRAINTS")

            for record in result:
                print(
                    record["name"],
                    record["type"],
                    record["labelsOrTypes"],
                    record["properties"]
                )

    finally:
        driver.close()
