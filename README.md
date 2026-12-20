# 🦠 Covid-19 Data Exploration (Streamlit)

Application Streamlit pour explorer les données COVID-19 : cas, décès et progression de la vaccination.

Les datasets `CovidDeaths.csv` et `CovidVaccinations.csv` sont chargés automatiquement depuis GitHub (dépôt `AlexAlkhatib/covid-sql-exploration`). Aucune clé API n'est nécessaire.

Application en ligne : https://covid-sql-exploration.streamlit.app

## Lancer l'application en local

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Dépendances : `streamlit`, `pandas`, `numpy` (voir `requirements.txt`).

## Déployer sur Streamlit Community Cloud

1. Pousser le projet sur GitHub.
2. Sur Streamlit Community Cloud, créer une application avec `streamlit_app.py` comme fichier principal.
3. Streamlit installe les dépendances depuis `requirements.txt`.
