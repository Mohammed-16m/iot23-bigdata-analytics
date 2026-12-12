
# Documentation Neo4j — Projet IoT-23

## 1. Rôle de Neo4j

Neo4j est utilisé comme base de données orientée graphe pour représenter et analyser les communications réseau du jeu de données IoT-23.

Dans l'architecture du projet :
- MongoDB stocke les enregistrements de communication.
- Neo4j représente les relations entre les adresses IP et les communications.
- Redis est destiné au traitement rapide des statistiques et des données temporelles.

Cette partie concerne la modélisation du graphe, l'importation des données et les requêtes d'analyse.

## 2. Modèle de graphe

Le modèle utilise deux types de nœuds et deux types de relations.

### Nœuds

- `IP` : représente une adresse IP observée dans une capture réseau.
- `Communication` : représente un flux de communication réseau.

### Relations

- `ORIGINATES` : relie l'adresse IP source à une communication.
- `TARGETS` : relie une communication à l'adresse IP destination.

Représentation :

```text
(:IP)-[:ORIGINATES]->(:Communication)-[:TARGETS]->(:IP)
```

### Clés techniques

Deux clés techniques sont utilisées :

- `capture_key` : identifie le contexte de capture à partir du scénario et du fichier source.
- `flow_key` : identifie un flux à partir du scénario, du fichier source et de son UID.

Ces clés sont calculées par SHA-256. Elles ne modifient pas le schéma commun des données.

Le modèle actuel identifie un nœud IP par la combinaison `address` et `capture_key`. Ce choix évite de fusionner automatiquement des adresses identiques provenant de captures différentes. Il reste à faire valider par l'équipe, car un modèle avec des IP globalement partagées faciliterait certaines analyses entre captures.

## 3. Propriétés des nœuds

### Nœud IP

- `address` : adresse IP.
- `capture_key` : identifiant technique du contexte de capture.

### Nœud Communication

Le nœud `Communication` conserve les 25 champs du schéma commun :

| Champ | Description |
|---|---|
| `ts` | Horodatage du flux |
| `uid` | Identifiant du flux |
| `id.orig_h` | Adresse IP source |
| `id.orig_p` | Port source |
| `id.resp_h` | Adresse IP destination |
| `id.resp_p` | Port destination |
| `proto` | Protocole réseau |
| `service` | Service réseau |
| `duration` | Durée du flux |
| `orig_bytes` | Octets envoyés par la source |
| `resp_bytes` | Octets envoyés par la destination |
| `conn_state` | État de la connexion |
| `local_orig` | Indique si la source est locale |
| `local_resp` | Indique si la destination est locale |
| `missed_bytes` | Octets manquants |
| `history` | Historique de la connexion |
| `orig_pkts` | Nombre de paquets source |
| `orig_ip_bytes` | Octets IP source |
| `resp_pkts` | Nombre de paquets destination |
| `resp_ip_bytes` | Octets IP destination |
| `tunnel_parents` | Informations sur les tunnels parents |
| `label` | Étiquette du flux |
| `detailed-label` | Étiquette détaillée |
| `scenario` | Scénario IoT-23 d'origine |
| `source_file` | Fichier source d'origine |

Le nœud `Communication` possède également les propriétés techniques `flow_key` et `capture_key`.

## 4. Contraintes d'unicité

Le module `schema.py` définit deux contraintes :

- `ip_identity` : unicité de la combinaison `address` et `capture_key` pour les nœuds `IP`.
- `communication_flow_key` : unicité de `flow_key` pour les nœuds `Communication`.

La fonction `create_constraints()` permet de créer ces contraintes si elles n'existent pas.

## 5. Conservation des données

L'importation respecte les règles suivantes :

- Conservation des 25 champs du schéma commun.
- Conservation des labels `label` et `detailed-label`.
- Conservation de la provenance avec `scenario` et `source_file`.
- Aucune conversion automatique des valeurs manquantes en zéro.
- Aucun remplacement des fichiers originaux.

**Attention concernant les valeurs nulles :** Neo4j ne stocke pas les propriétés ayant une valeur `None`. Lorsqu'une valeur source est manquante, la propriété correspondante est omise du nœud. Une lecture Cypher de cette propriété renvoie `null`.

## 6. Source des données

La source prévue pour l'importation est constituée des fichiers Parquet nettoyés et validés selon le schéma commun du projet.

Les fichiers originaux IoT-23 restent la source de référence. Les fichiers CSV prétraités provenant de Kaggle ne doivent pas remplacer les données originales.

Les fichiers Parquet volumineux ne doivent pas être ajoutés au dépôt GitHub.

## 7. Configuration

La connexion Python utilise les variables d'environnement suivantes :

- `NEO4J_URI`
- `NEO4J_USER`
- `NEO4J_PASSWORD`

Exemple de configuration dans PowerShell :

```powershell
$env:NEO4J_URI = "bolt://localhost:7687"
$env:NEO4J_USER = "neo4j"
$secure = Read-Host "Mot de passe Neo4j" -AsSecureString
$env:NEO4J_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
```

Ne jamais publier le mot de passe dans GitHub.

## 8. Organisation du module

```text
src/
└── neo4j/
    ├── __init__.py
    ├── connection.py
    ├── schema.py
    ├── importer.py
    └── queries.py

tests/
└── neo4j/
    ├── test_importer.py
    └── test_queries.py

docs/
└── neo4j.md
```

### Fichiers Python

- `connection.py` : création et vérification de la connexion Neo4j.
- `schema.py` : création et affichage des contraintes.
- `importer.py` : validation, préparation et importation des données Parquet par lots.
- `queries.py` : requêtes de statistiques et d'analyse.

## 9. Utilisation

Après avoir démarré le serveur Neo4j et configuré les variables d'environnement :

Créer les contraintes :

```python
from src.neo4j.schema import create_constraints

create_constraints()
```

Importer un fichier Parquet :

```python
from src.neo4j.importer import import_parquet

nombre = import_parquet(
    "chemin/vers/fichier.parquet",
    batch_size=500
)

print("Communications importées :", nombre)
```

Les contraintes doivent être créées avant le premier import.

### Requêtes disponibles

Le module `queries.py` propose notamment :

- `count_nodes()` : compter les nœuds par type.
- `count_relationships()` : compter les relations par type.
- `get_communication_statistics()` : statistiques générales.
- `get_top_source_ips(limit=10)` : adresses IP sources les plus actives.
- `get_top_destination_ips(limit=10)` : adresses IP destinataires les plus sollicitées.
- `get_protocol_distribution()` : répartition des protocoles.
- `get_label_distribution()` : répartition des labels.
- `get_detailed_label_distribution()` : répartition des labels détaillés.

## 10. Tests et vérifications

Les tests automatisés sont exécutés avec :

```powershell
python -m pytest .\tests\neo4j\ -v
```

Les tests de l'importateur vérifient notamment :
- la génération des clés techniques ;
- la validation des champs obligatoires ;
- la conservation des colonnes ;
- la gestion des valeurs manquantes.

Les tests des requêtes vérifient les fonctions disponibles et la validation de leurs paramètres. Ils utilisent des simulations pour tester les fonctions sans dépendre d'un serveur Neo4j.

Une vérification complémentaire sur le serveur Neo4j permet de contrôler l'importation réelle.

## 11. État de validation

Lors des essais locaux, deux petits fichiers Parquet ont été importés :

- `CTU-Honeypot-Capture-4-1.parquet` : 452 communications.
- `CTU-IoT-Malware-Capture-20-1.parquet` : 3 209 communications.

Les vérifications ont notamment montré :
- 3 661 nœuds `Communication` ;
- 58 nœuds `IP` ;
- 3 661 relations `ORIGINATES` ;
- 3 661 relations `TARGETS`.

Les réimportations de ces fichiers n'ont pas augmenté les nombres de nœuds et de relations, ce qui vérifie le comportement idempotent sur ces échantillons.

Les 45 tests automatisés actuels sont réussis.

**Limite :** ces résultats concernent uniquement les deux fichiers d'essai. L'importation complète des 22 fichiers Parquet n'a pas été réalisée.

## 12. Points à valider avec l'équipe

- Confirmer le choix de `capture_key` dans l'identité des nœuds `IP`.
- Confirmer l'intégration du module avec le format Parquet commun.
- Effectuer les tests d'intégration avec MongoDB et Redis.
- Valider les performances sur un volume représentatif de données.
