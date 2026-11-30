# Pipeline Big Data : taxis jaunes de New York

Pipeline complet : données brutes Parquet, nettoyage et analyse avec Apache Spark (PySpark), puis tableau de bord interactif avec Streamlit et Plotly.

**Données** : NYC TLC Yellow Taxi, janvier 2025 (3 475 226 courses).
Source : https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## Architecture

Parquet brut -> nettoyage Spark -> transformations et agrégations Spark -> cube CSV -> dashboard Streamlit

## Résultats du nettoyage

- 3 475 226 lignes avant, 3 232 660 après (6,98 % retirées).
- Règles : distance entre 0,1 et 100 miles, prix entre 3 et 500 $, pourboire entre 0 et 100 $, total > 0, départ en janvier 2025, arrivée après le départ.
- Les seuils ont été choisis après mesure des anomalies (`check_anomalies.py`).

## Questions analysées

1. **Affluence** : pic à 18 h, creux à 4 h. Les totaux par jour sont corrigés du nombre de jours (janvier 2025 compte 5 mercredis, jeudis et vendredis).
2. **Prix** : le prix moyen culmine vers 5 h (25,45 $), car les courses y sont plus longues (5,82 miles en moyenne).
3. **Distance et prix** : corrélation de 0,947.
4. **Pourboires** : environ 26 % du prix pour les paiements par carte. Les pourboires en espèces ne sont pas enregistrés dans les données (ils apparaissent à 0 $).

## Structure du projet

| Fichier | Rôle |
|---|---|
| `check_anomalies.py` | compte les valeurs aberrantes |
| `clean_data.py` | nettoyage, écrit `data/clean/` |
| `transform_data.py`, `q2_prix.py`, `q3_distance.py`, `q4_pourboire.py` | analyses par question |
| `export_csv.py` | exporte les résultats agrégés dans `outputs/` |
| `build_cube.py` | construit `outputs/cube.csv` (sommes et effectifs, pour des moyennes exactes avec filtres) |
| `app.py` | tableau de bord Streamlit |

## Lancer le dashboard

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
## Aperçu

![Pourboires](docs/dashboard-1.png)
![Prix](docs/dashboard-2.png)
![Affluence](docs/dashboard-3.png)
![Affluence](docs/dashboard-4.png)

## Régénérer les données (optionnel)

Nécessite Java et PySpark (`pip install pyspark pandas pyarrow`). Télécharger `yellow_tripdata_2025-01.parquet` depuis le site de la TLC dans `data/`, puis :

```bash
python clean_data.py
python build_cube.py
```

## Technologies

Python, Apache Spark (PySpark), Parquet, pandas, Plotly, Streamlit.
