
from src.neo4j.connection import create_driver


def _execute_read(query, **parameters):
    """
    Exécuter une requête de lecture dans Neo4j
    et retourner les résultats sous forme de dictionnaires.
    """

    driver = create_driver()

    try:
        driver.verify_connectivity()

        with driver.session() as session:
            result = session.run(query, **parameters)

            return [dict(record) for record in result]

    finally:
        driver.close()


def count_nodes():
    """Compter les nœuds par type."""

    query = """
    MATCH (n)
    RETURN
        labels(n) AS type_noeud,
        count(n) AS nombre
    ORDER BY type_noeud
    """

    return _execute_read(query)


def count_relationships():
    """Compter les relations par type."""

    query = """
    MATCH ()-[r]->()
    RETURN
        type(r) AS type_relation,
        count(r) AS nombre
    ORDER BY type_relation
    """

    return _execute_read(query)


def get_communication_statistics():
    """Calculer les statistiques générales des communications."""

    query = """
    MATCH (c:Communication)
    RETURN
        count(c) AS total_communications,
        count(DISTINCT c.proto) AS protocoles,
        count(DISTINCT c.label) AS labels,
        count(DISTINCT c.`detailed-label`) AS labels_detailles
    """

    results = _execute_read(query)

    return results[0]


def get_top_source_ips(limit=10):
    """Retourner les IP sources les plus actives."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("limit doit être un entier strictement positif.")

    query = """
    MATCH (ip:IP)-[:ORIGINATES]->(c:Communication)
    RETURN
        ip.address AS adresse_ip,
        count(c) AS communications_emises
    ORDER BY communications_emises DESC, adresse_ip
    LIMIT $limit
    """

    return _execute_read(query, limit=limit)


def get_top_destination_ips(limit=10):
    """Retourner les IP destinataires les plus sollicitées."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("limit doit être un entier strictement positif.")

    query = """
    MATCH (c:Communication)-[:TARGETS]->(ip:IP)
    RETURN
        ip.address AS adresse_ip,
        count(c) AS communications_recues
    ORDER BY communications_recues DESC, adresse_ip
    LIMIT $limit
    """

    return _execute_read(query, limit=limit)


def get_protocol_distribution():
    """Retourner la répartition des protocoles."""

    query = """
    MATCH (c:Communication)
    RETURN
        c.proto AS protocole,
        count(*) AS nombre
    ORDER BY nombre DESC, protocole
    """

    return _execute_read(query)


def get_label_distribution():
    """Retourner la répartition des labels."""

    query = """
    MATCH (c:Communication)
    RETURN
        c.label AS label,
        count(*) AS nombre
    ORDER BY nombre DESC, label
    """

    return _execute_read(query)


def get_detailed_label_distribution():
    """Retourner la répartition des labels détaillés."""

    query = """
    MATCH (c:Communication)
    RETURN
        c.`detailed-label` AS label_detaille,
        count(*) AS nombre
    ORDER BY nombre DESC
    """

    return _execute_read(query)
