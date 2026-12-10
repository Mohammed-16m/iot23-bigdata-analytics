
# MongoDB - IoT-23 Big Data Analytics

## 1. Objectif

MongoDB est utilisé pour stocker les données des communications réseau extraites du dataset IoT-23.

Chaque document représente une communication réseau (network flow).

## 2. Base de données

- Database : `iot23_db`
- Collection : `network_flows`

## 3. Source des données

Les données proviennent des fichiers originaux IoT-23.

Elles sont extraites, nettoyées et validées avant leur importation dans MongoDB.

Format utilisé : Parquet.

## 4. Structure des documents

| Champ MongoDB | Champ original | Description |
|---|---|---|
| timestamp | ts | Date de la communication |
| uid | uid | Identifiant du flux |
| orig_ip | id.orig_h | Adresse IP source |
| orig_port | id.orig_p | Port source |
| resp_ip | id.resp_h | Adresse IP destination |
| resp_port | id.resp_p | Port destination |
| proto | proto | Protocole réseau |
| service | service | Service réseau |
| duration | duration | Durée de communication |
| orig_bytes | orig_bytes | Octets envoyés |
| resp_bytes | resp_bytes | Octets reçus |
| conn_state | conn_state | État de connexion |
| label | label | Benign ou Malicious |
| detailed_label | detailed-label | Label détaillé |
| scenario | scenario | Scénario IoT-23 |
| source_file | source_file | Fichier source |

## 5. Fonctionnalités

- Connexion à MongoDB.
- Importation des fichiers Parquet par lots.
- Prévention des doublons grâce à un identifiant stable.
- Comptage du nombre total de communications.
- Analyse des labels Benign et Malicious.
- Répartition par protocole.
- Identification des IP sources les plus fréquentes.
- Statistiques par scénario et état de connexion.

## 6. Fichiers du projet

- `src/mongodb/connection.py` : connexion à MongoDB.
- `src/mongodb/import_parquet.py` : importation des données.
- `src/mongodb/queries.py` : requêtes et statistiques.
- `tests/mongodb/test_mongodb.py` : tests MongoDB.

## 7. État d'avancement

- [x] Structure des fichiers créée.
- [x] Code de connexion préparé.
- [x] Script d'importation préparé.
- [x] Requêtes d'analyse préparées.
- [ ] Installation et démarrage de MongoDB.
- [ ] Importation des données.
- [ ] Exécution des requêtes.
- [ ] Tests et mesures de performance.
