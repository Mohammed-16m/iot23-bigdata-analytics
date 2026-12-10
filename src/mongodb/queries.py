
from connection import get_database

COLLECTION_NAME = "network_flows"


def get_collection():
    db = get_database()

    if db is None:
        return None

    return db[COLLECTION_NAME]


def total_flows(collection):
    return collection.count_documents({})


def count_by_label(collection):
    return list(collection.aggregate([
        {
            "$group": {
                "_id": "$label",
                "total": {"$sum": 1}
            }
        }
    ]))


def count_by_protocol(collection):
    return list(collection.aggregate([
        {
            "$group": {
                "_id": "$proto",
                "total": {"$sum": 1}
            }
        },
        {"$sort": {"total": -1}}
    ]))


def top_source_ips(collection, limit=10):
    return list(collection.aggregate([
        {
            "$group": {
                "_id": "$orig_ip",
                "total": {"$sum": 1}
            }
        },
        {"$sort": {"total": -1}},
        {"$limit": limit}
    ]))


def count_by_scenario(collection):
    return list(collection.aggregate([
        {
            "$group": {
                "_id": "$scenario",
                "total": {"$sum": 1}
            }
        },
        {"$sort": {"total": -1}}
    ]))


def count_by_connection_state(collection):
    return list(collection.aggregate([
        {
            "$group": {
                "_id": "$conn_state",
                "total": {"$sum": 1}
            }
        },
        {"$sort": {"total": -1}}
    ]))


def main():
    collection = get_collection()

    if collection is None:
        return

    print("Total flows :", total_flows(collection))
    print("\nRépartition par label :")
    print(count_by_label(collection))

    print("\nRépartition par protocole :")
    print(count_by_protocol(collection))

    print("\nTop 10 IP sources :")
    print(top_source_ips(collection))

    print("\nRépartition par scénario :")
    print(count_by_scenario(collection))

    print("\nÉtats des connexions :")
    print(count_by_connection_state(collection))


if __name__ == "__main__":
    main()
