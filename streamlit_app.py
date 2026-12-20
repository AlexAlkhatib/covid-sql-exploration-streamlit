# ============================================================
# STREAMLIT APP - COVID-19 DATA EXPLORATION
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np


# ------------------------------------------------------------
# 1. CONFIGURATION DE LA PAGE
# ------------------------------------------------------------

st.set_page_config(
    page_title="Covid-19 Data Exploration",
    page_icon="🦠",
    layout="wide"
)

st.title("🦠 Covid-19 Data Exploration")

st.write(
    "Cette application permet d'explorer les données du COVID-19, "
    "d'analyser les cas, les décès et la progression de la vaccination. "
    "Les datasets sont chargés automatiquement depuis GitHub."
)

st.divider()


# ------------------------------------------------------------
# 2. URL DES DATASETS GITHUB
# ------------------------------------------------------------

DEATHS_URL = (
    "https://raw.githubusercontent.com/"
    "AlexAlkhatib/covid-sql-exploration/"
    "main/data/CovidDeaths.csv"
)

VACCINATIONS_URL = (
    "https://raw.githubusercontent.com/"
    "AlexAlkhatib/covid-sql-exploration/"
    "main/data/CovidVaccinations.csv"
)


# ------------------------------------------------------------
# 3. CHARGEMENT AUTOMATIQUE DES DONNÉES
# ------------------------------------------------------------

@st.cache_data(show_spinner=False)
def load_datasets():

    deaths = pd.read_csv(
        DEATHS_URL,
        low_memory=False
    )

    vaccinations = pd.read_csv(
        VACCINATIONS_URL,
        low_memory=False
    )

    return deaths, vaccinations


try:

    with st.spinner("Chargement des datasets depuis GitHub..."):

        deaths_raw, vaccinations_raw = load_datasets()

    st.success(
        "Les datasets COVID-19 et Vaccinations "
        "ont été chargés avec succès depuis GitHub !"
    )

except Exception as e:

    st.error(
        f"Erreur lors du chargement des datasets : {e}"
    )

    st.stop()


# ------------------------------------------------------------
# 4. FONCTION DE PRÉPARATION DES DONNÉES
# ------------------------------------------------------------

def prepare_data(deaths, vaccinations):

    deaths = deaths.copy()
    vaccinations = vaccinations.copy()

    # Vérification des colonnes indispensables

    required_deaths = [
        "continent", "location", "date",
        "population", "total_cases", "new_cases",
        "total_deaths", "new_deaths"
    ]

    required_vaccinations = [
        "location", "date", "new_vaccinations"
    ]

    missing_deaths = [
        col for col in required_deaths
        if col not in deaths.columns
    ]

    missing_vaccinations = [
        col for col in required_vaccinations
        if col not in vaccinations.columns
    ]

    if missing_deaths or missing_vaccinations:

        errors = []

        if missing_deaths:
            errors.append(
                "Colonnes manquantes dans CovidDeaths.csv : "
                + ", ".join(missing_deaths)
            )

        if missing_vaccinations:
            errors.append(
                "Colonnes manquantes dans CovidVaccinations.csv : "
                + ", ".join(missing_vaccinations)
            )

        raise ValueError("\n".join(errors))

    # Conversion des dates

    deaths["date"] = pd.to_datetime(
        deaths["date"],
        errors="coerce"
    )

    vaccinations["date"] = pd.to_datetime(
        vaccinations["date"],
        errors="coerce"
    )

    # Conversion des colonnes numériques

    numeric_columns = [
        "population",
        "total_cases",
        "new_cases",
        "total_deaths",
        "new_deaths"
    ]

    for col in numeric_columns:

        deaths[col] = pd.to_numeric(
            deaths[col],
            errors="coerce"
        )

    vaccinations["new_vaccinations"] = pd.to_numeric(
        vaccinations["new_vaccinations"],
        errors="coerce"
    )

    # Suppression des lignes sans pays ou date

    deaths = deaths.dropna(
        subset=["location", "date"]
    )

    vaccinations = vaccinations.dropna(
        subset=["location", "date"]
    )

    # Tri des données

    deaths = deaths.sort_values(
        ["location", "date"]
    )

    # --------------------------------------------------------
    # JOINTURE COVID ET VACCINATIONS
    # --------------------------------------------------------

    deaths_vaccine = deaths[
        ["continent", "location", "date", "population"]
    ]

    vaccinations_data = vaccinations[
        ["location", "date", "new_vaccinations"]
    ]

    merged = pd.merge(
        deaths_vaccine,
        vaccinations_data,
        on=["location", "date"],
        how="inner"
    )

    merged = merged.sort_values(
        ["location", "date"]
    )

    # Calcul du nombre cumulé de vaccinations

    merged["RollingPeopleVaccinated"] = (
        merged.groupby("location")["new_vaccinations"]
        .transform(lambda x: x.fillna(0).cumsum())
    )

    # Pourcentage de la population vaccinée

    merged["percent_population_vaccinated"] = (
        merged["RollingPeopleVaccinated"]
        / merged["population"].replace(0, np.nan)
    ) * 100

    return deaths, merged


# ------------------------------------------------------------
# 5. PRÉPARATION DES DONNÉES
# ------------------------------------------------------------

try:

    deaths, merged = prepare_data(
        deaths_raw,
        vaccinations_raw
    )

except Exception as e:

    st.error(
        f"Erreur pendant la préparation des données : {e}"
    )

    st.stop()


# ------------------------------------------------------------
# 6. INFORMATIONS GÉNÉRALES SUR LES DATASETS
# ------------------------------------------------------------

st.header("📂 Présentation des datasets")

col1, col2 = st.columns(2)

with col1:

    st.subheader("CovidDeaths")

    st.metric(
        "Nombre de lignes",
        deaths.shape[0]
    )

    st.metric(
        "Nombre de colonnes",
        deaths.shape[1]
    )

    st.dataframe(
        deaths.head(5),
        use_container_width=True
    )

with col2:

    st.subheader("CovidVaccinations")

    st.metric(
        "Nombre de lignes",
        vaccinations_raw.shape[0]
    )

    st.metric(
        "Nombre de colonnes",
        vaccinations_raw.shape[1]
    )

    st.dataframe(
        vaccinations_raw.head(5),
        use_container_width=True
    )


# Garder uniquement les lignes correspondant aux pays

global_data = deaths[
    deaths["continent"].notna()
].copy()

if global_data.empty:

    st.error(
        "Aucune donnée avec un continent renseigné."
    )

    st.stop()


st.divider()


# ------------------------------------------------------------
# 7. TABLEAU DE BORD GLOBAL
# ------------------------------------------------------------

st.header("🌍 Vue d'ensemble mondiale")

total_cases = global_data["new_cases"].sum()
total_deaths = global_data["new_deaths"].sum()

death_percentage = (
    total_deaths / total_cases * 100
    if total_cases != 0 else 0
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total des nouveaux cas",
        f"{total_cases:,.0f}"
    )

with col2:

    st.metric(
        "Total des nouveaux décès",
        f"{total_deaths:,.0f}"
    )

with col3:

    st.metric(
        "Taux de mortalité calculé",
        f"{death_percentage:.2f}%"
    )

st.caption(
    "Indicateurs calculés à partir de la somme des nouveaux cas "
    "et des nouveaux décès enregistrés dans le dataset."
)


# ------------------------------------------------------------
# 8. ANALYSE PAR PAYS
# ------------------------------------------------------------

st.divider()

st.header("🌎 Analyse par pays")

countries = sorted(
    global_data["location"].dropna().unique()
)

selected_country = st.selectbox(
    "Sélectionner un pays",
    countries,
    index=(
        countries.index("Algeria")
        if "Algeria" in countries else 0
    )
)

country_data = global_data[
    global_data["location"] == selected_country
].copy()

country_data = country_data.sort_values("date")

# Taux de mortalité

country_data["death_percentage"] = (
    country_data["total_deaths"]
    / country_data["total_cases"].replace(0, np.nan)
) * 100

# Taux d'infection

country_data["covid_percentage"] = (
    country_data["total_cases"]
    / country_data["population"].replace(0, np.nan)
) * 100

last_row = country_data.iloc[-1]

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total des cas",
        f"{last_row['total_cases']:,.0f}"
        if pd.notna(last_row["total_cases"]) else "N/A"
    )

with col2:

    st.metric(
        "Total des décès",
        f"{last_row['total_deaths']:,.0f}"
        if pd.notna(last_row["total_deaths"]) else "N/A"
    )

with col3:

    st.metric(
        "Population infectée (%)",
        (
            f"{last_row['covid_percentage']:.2f}%"
            if pd.notna(last_row["covid_percentage"])
            else "N/A"
        )
    )

# Évolution des cas

st.subheader(
    f"Évolution des cas - {selected_country}"
)

cases_chart = country_data[
    ["date", "total_cases"]
].set_index("date")

st.line_chart(cases_chart)

# Évolution des décès

st.subheader(
    f"Évolution des décès - {selected_country}"
)

deaths_chart = country_data[
    ["date", "total_deaths"]
].set_index("date")

st.line_chart(deaths_chart)


# ------------------------------------------------------------
# 9. PAYS AVEC LES TAUX D'INFECTION LES PLUS ÉLEVÉS
# ------------------------------------------------------------

st.divider()

st.header(
    "📊 Pays avec les taux d'infection les plus élevés"
)

infection_data = (
    global_data.groupby("location", as_index=False)
    .agg(
        population=("population", "max"),
        HighestInfectionCount=("total_cases", "max")
    )
)

infection_data["percent_of_population_infected"] = (
    infection_data["HighestInfectionCount"]
    / infection_data["population"].replace(0, np.nan)
) * 100

infection_data = infection_data.sort_values(
    "percent_of_population_infected",
    ascending=False
).head(10)

st.dataframe(
    infection_data,
    use_container_width=True,
    hide_index=True
)

st.bar_chart(
    infection_data.set_index("location")[
        "percent_of_population_infected"
    ]
)


# ------------------------------------------------------------
# 10. PAYS AVEC LE PLUS GRAND NOMBRE DE DÉCÈS
# ------------------------------------------------------------

st.divider()

st.header(
    "⚰️ Pays avec le plus grand nombre de décès"
)

death_data = (
    global_data.groupby("location", as_index=False)
    .agg(
        total_death_count=("total_deaths", "max")
    )
    .sort_values(
        "total_death_count",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    death_data,
    use_container_width=True,
    hide_index=True
)

st.bar_chart(
    death_data.set_index("location")
)


# ------------------------------------------------------------
# 11. ANALYSE DES DÉCÈS PAR CONTINENT
# ------------------------------------------------------------

st.divider()

st.header("🌍 Nombre de décès par continent")

continent_data = (
    global_data.groupby("continent", as_index=False)
    .agg(
        total_death_count=("total_deaths", "max")
    )
    .sort_values(
        "total_death_count",
        ascending=False
    )
)

st.dataframe(
    continent_data,
    use_container_width=True,
    hide_index=True
)

st.bar_chart(
    continent_data.set_index("continent")
)


# ------------------------------------------------------------
# 12. ANALYSE DE LA VACCINATION
# ------------------------------------------------------------

st.divider()

st.header("💉 Analyse de la vaccination")

if merged.empty:

    st.warning(
        "Aucune donnée de vaccination commune "
        "aux deux datasets n'a été trouvée."
    )

else:

    vaccinated_countries = sorted(
        merged["location"].dropna().unique()
    )

    selected_vaccine_country = st.selectbox(
        "Sélectionner un pays pour la vaccination",
        vaccinated_countries
    )

    vaccine_data = merged[
        merged["location"] == selected_vaccine_country
    ].copy()

    vaccine_data = vaccine_data.sort_values("date")

    last_vaccine = vaccine_data.dropna(
        subset=["percent_population_vaccinated"]
    )

    if not last_vaccine.empty:

        last_vaccine_row = last_vaccine.iloc[-1]

        st.metric(
            "Population vaccinée cumulée (%)",
            f"{last_vaccine_row['percent_population_vaccinated']:.2f}%"
        )

    st.subheader("Progression de la vaccination")

    vaccination_chart = vaccine_data[
        ["date", "percent_population_vaccinated"]
    ].set_index("date")

    st.line_chart(vaccination_chart)

    st.subheader("Données de vaccination")

    st.dataframe(
        vaccine_data[
            [
                "location",
                "date",
                "population",
                "new_vaccinations",
                "RollingPeopleVaccinated",
                "percent_population_vaccinated"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ------------------------------------------------------------
# 13. TÉLÉCHARGEMENT DES RÉSULTATS
# ------------------------------------------------------------

st.divider()

st.header("⬇️ Télécharger les résultats")

col1, col2 = st.columns(2)

with col1:

    deaths_csv = deaths.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Télécharger CovidDeaths nettoyé",
        data=deaths_csv,
        file_name="CovidDeaths_Cleaned.csv",
        mime="text/csv"
    )

with col2:

    vaccination_csv = merged.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Télécharger les données de vaccination",
        data=vaccination_csv,
        file_name="CovidVaccinations_Analysis.csv",
        mime="text/csv"
    )


# ------------------------------------------------------------
# 14. INFORMATIONS SUR LE PROJET
# ------------------------------------------------------------

st.divider()

st.caption(
    "Projet personnel de Data Analysis | "
    "SQL • Python • Pandas • Streamlit • Data Visualization"
)