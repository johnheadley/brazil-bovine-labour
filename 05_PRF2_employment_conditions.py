
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import norm
from pathlib import Path
import matplotlib.pyplot as plt

# ============================================================
# 1. DOSSIER, ANNEES ET VARIABLES
# ============================================================

folder = Path(r"C:\Users\ansel\Downloads")
years = range(2012, 2026)

cols = ["V2009", "V2007", "UF", "V4013", "V1028", "VD4002", "VD4009", "V4019", "VD4016", "V4039", "VD3004"]

# Vérifier les variables présentes dans chaque fichier
for annee in years:
    chemin = folder / f"pnadc_Q3_{annee}.npz"

    with np.load(chemin) as data:
        manquantes = [c for c in cols if c not in data.files]

        if manquantes:
            raise ValueError(f"Année {annee}, variables absentes : {manquantes}")

print("Vérification des fichiers terminée.")

# Nos trois variables expliquées
modeles = {"revenu": "log_hourly", "formalite": "formal", "heures": "hours"}

# Listes destinées à recevoir les données par année
parties = {nom: [] for nom in modeles}

# ============================================================
# 2. CHARGER ET PREPARER CHAQUE ANNEE
# ============================================================

for annee in years:

    with np.load(folder / f"pnadc_Q3_{annee}.npz") as data:

        age = data["V2009"]
        secteur = data["V4013"]
        poids = data["V1028"]
        sexe = data["V2007"]
        region = data["UF"] // 10

        # Conserver tous les travailleurs employés valides
        keep = ((age >= 15) & (data["VD4002"] == 1) & (secteur != 0) & np.isfinite(secteur) & (poids > 0) & np.isfinite(poids) & np.isin(sexe, [1, 2]) & np.isin(region, [1, 2, 3, 4, 5]))

        df = pd.DataFrame({"age": age[keep], "female": (sexe[keep] == 2).astype(int), "region": region[keep].astype(int), "industry": secteur[keep], "weight": poids[keep], "status": data["VD4009"][keep], "cnpj": data["V4019"][keep], "income": data["VD4016"][keep], "hours": data["V4039"][keep], "education": data["VD3004"][keep]})

    df["year"] = annee

    # Définir les trois groupes sectoriels
    df["groupe"] = np.select([df["industry"] == 1201, df["industry"] == 10010], ["amont", "aval"], default="hors_filiere") #np.select([conditions], [valeurs], default=valeur_par_defaut)

    # ========================================================
    # 3. CONSTRUIRE LES TROIS VARIABLES EXPLIQUEES
    # ========================================================

    # PRF 2A : revenu horaire nominal
    df["log_hourly"] = np.nan

    salaire_valide = ((df["income"] > 0) & np.isfinite(df["income"]) & df["hours"].between(1, 120))

    df.loc[salaire_valide, "log_hourly"] = np.log(df.loc[salaire_valide, "income"] / (df.loc[salaire_valide, "hours"] * 52 / 12))

    # PRF 2B : emploi formel
    df["formal"] = np.nan

    # Emplois salariés enregistrés et statutaires
    df.loc[df["status"].isin([1, 3, 5, 7]), "formal"] = 1

    # Salariés non enregistrés et aides familiaux
    df.loc[df["status"].isin([2, 4, 6, 10]), "formal"] = 0

    # Indépendants et employeurs : vérifier le CNPJ
    independants = df["status"].isin([8, 9])

    df.loc[independants & (df["cnpj"] == 1), "formal"] = 1

    df.loc[independants & (df["cnpj"] == 2), "formal"] = 0

    # PRF 2C : heures habituelles hebdomadaires
    df.loc[~df["hours"].between(1, 120), "hours"] = np.nan #~ signifie NON. Il inverse le résultat :

    # ========================================================
    # 4. PREPARER LES OBSERVATIONS DES TROIS MODELES
    # ========================================================

    for nom, ycol in modeles.items():

        # Conserver les observations valides du modèle
        valide = np.isfinite(df[ycol])

        if nom == "revenu":
            valide &= df["education"].isin(range(1, 8))

        sous = df.loc[valide].copy()

        if sous.empty:
            raise ValueError(f"Aucune observation : {nom}, {annee}")

        # Donner le même poids total à chaque année
        sous["w"] = (sous["weight"] / sous["weight"].sum())

        # Quantités nécessaires à la WLS pondérée
        sous["wy"] = sous["w"] * sous[ycol]
        sous["w2"] = sous["w"] ** 2
        sous["w2y"] = sous["w2"] * sous[ycol]
        sous["w2y2"] = sous["w2"] * sous[ycol] ** 2

        # Regrouper les individus partageant les mêmes X
        cles = ["year", "groupe", "age", "female", "region"]

        if nom == "revenu":
            cles.append("education")

        tab = sous.groupby(cles, observed=True).agg(n=("w", "size"), sw=("w", "sum"), swy=("wy", "sum"), sw2=("w2", "sum"), sw2y=("w2y", "sum"), sw2y2=("w2y2", "sum")).reset_index()

        parties[nom].append(tab)

    print(f"Année {annee} préparée : {len(df)} travailleurs")


# ============================================================
# 5. ESTIMER LES TROIS REGRESSIONS WLS
# ============================================================

for nom, ycol in modeles.items():

    # Fusionner les données regroupées des 14 années
    tab = pd.concat(parties[nom], ignore_index=True)

    tab["age10"] = (tab["age"] - 40) / 10

    # Variable expliquée moyenne de chaque groupe
    tab["y_moyen"] = tab["swy"] / tab["sw"] #On a regrouper les individu avec les memes varaibles epxlicatives donc on garde une ligne avec un outcome moyen pour ces individu

    # Vérifier les trois secteurs chaque année
    for annee in years:
        groupes = set(tab.loc[tab["year"] == annee, "groupe"])

        if groupes != {"hors_filiere", "amont", "aval"}:
            raise ValueError(f"Groupes incomplets : {nom}, {annee}")

    # Une seule régression avec indicatrices annuelles,
    # groupes sectoriels et interactions
    formule = ('y_moyen ~ C(year, Treatment(reference=2012))'' * C(groupe, Treatment(reference="hors_filiere"))'' + age10 + I(age10**2) + female + C(region)')

    # L'éducation est ajoutée au modèle salarial
    if nom == "revenu":
        formule += " + C(education)"

    regression = smf.wls(formule, data=tab, weights=tab["sw"])

    resultat = regression.fit()

    # ========================================================
    # 6. ERREURS-TYPES ROBUSTES HC1
    # ========================================================

    # Retrouver la matrice explicative de la régression
    Xm = resultat.model.exog
    sw = tab["sw"].to_numpy()

    # Valeurs ajustées pour les groupes
    mu = np.asarray(resultat.predict(tab))

    # Reconstituer les erreurs individuelles au carré
    m = ( tab["sw2y2"].to_numpy() - 2 * mu * tab["sw2y"].to_numpy() + mu**2 * tab["sw2"].to_numpy())

    m = np.maximum(m, 0)

    # Matrice de covariance robuste
    gram = Xm.T @ (sw[:, None] * Xm)
    inverse = np.linalg.inv(gram)
    meat = Xm.T @ (m[:, None] * Xm)

    n = int(tab["n"].sum())
    k = Xm.shape[1]

    cov = ((n / (n - k)) * (inverse @ meat @ inverse))

    erreurs_types = np.sqrt(np.maximum(np.diag(cov), 0))

    # Statistiques z et p-values
    z = resultat.params.to_numpy() / erreurs_types
    p_values = 2 * norm.sf(np.abs(z))

    table = pd.DataFrame({"coefficient": resultat.params, "erreur_type_HC1": erreurs_types, "p_value_HC1": p_values})

    print(f"\nPRF 2 : {nom.upper()}")
    print("Observations :", n)
    print(table.round(4).to_string())

    table.to_csv(folder / f"PRF2_{nom}_coefficients.csv")

    # ========================================================
    # 7. PREDICTIONS STANDARDISEES PAR ANNEE ET SECTEUR
    # ========================================================

    # Population de référence : travailleurs de 2012
    reference = tab.loc[tab["year"] == 2012].copy()

    lignes = []

    for annee in years:

        for groupe in ["hors_filiere", "amont", "aval"]:

            # Garder les caractéristiques de 2012
            simulation = reference.copy()

            # Modifier l'année et le groupe étudiés
            simulation["year"] = annee
            simulation["groupe"] = groupe

            # Calculer les prédictions ajustées
            prediction = resultat.predict(simulation)

            moyenne = np.average(prediction, weights=reference["sw"])

            lignes.append([annee, groupe, moyenne])

    ajuste = pd.DataFrame(lignes, columns=["annee", "groupe", "valeur_ajustee"])

    ajuste.to_csv(folder / f"PRF2_{nom}_ajuste.csv", index=False)

    # ========================================================
    # 8. COMPARAISON AVEC LE RESTE DE L'ECONOMIE
    # ========================================================

    pivot = ajuste.pivot(index="annee", columns="groupe", values="valeur_ajustee")

    comparaison = pd.DataFrame({"annee": list(years)})

    for groupe in ["amont", "aval"]:

        # Écart du secteur bovin au reste de l'économie
        ecart = pivot[groupe] - pivot["hors_filiere"]

        # Variation de cet écart par rapport à 2012
        difference = ecart - ecart.loc[2012]

        if nom == "revenu":

            # Pourcentage : évolution relative
            # du rapport salarial entre les secteurs
            comparaison[f"{groupe}_evolution_pct"] = (100 * (np.exp(difference.to_numpy()) - 1))

        elif nom == "formalite":

            # Points de pourcentage
            comparaison[f"{groupe}_variation_points"] = (100 * difference.to_numpy())

        else:

            # Heures hebdomadaires
            comparaison[f"{groupe}_variation_heures"] = (difference.to_numpy())

    print("\nComparaison par rapport aux autres secteurs :")
    print(comparaison.round(3).to_string(index=False))

    comparaison.to_csv(folder / f"PRF2_{nom}_comparaison.csv",index=False)

print("\nLes trois modèles PRF 2 sont terminés.")
print("Résultats enregistrés dans Downloads.")


# ============================================================
# 9. GRAPHIQUES DES TROIS PRF 2
# ============================================================

# Informations pour les trois graphiques
    graphiques = [("revenu", "evolution_pct", "Évolution relative du revenu horaire", "Évolution relative depuis 2012 (%)"), ("formalite", "variation_points", "Évolution relative de la formalité", "Variation depuis 2012 (points de %)"), ("heures", "variation_heures", "Évolution relative des heures travaillées", "Variation depuis 2012 (heures/semaine)")]

# Créer un graphique pour chaque modèle
for nom, suffixe, titre, unite in graphiques:

    # Lire le fichier CSV déjà créé
    donnees = pd.read_csv(folder / f"PRF2_{nom}_comparaison.csv")

    plt.figure(figsize=(10, 5))

    # Courbe de l'amont
    plt.plot(donnees["annee"], donnees[f"amont_{suffixe}"], marker="o", label="Amont : élevage")

    # Courbe de l'aval
    plt.plot(donnees["annee"], donnees[f"aval_{suffixe}"], marker="s", label="Aval : transformation")

    # Ligne horizontale de référence
    plt.axhline(0, color="gray", linestyle="--")

    plt.title(titre)
    plt.xlabel("Année")
    plt.ylabel(unite)

    plt.xticks(range(2012, 2026), rotation=45)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    # Enregistrer le graphique
    plt.savefig(folder / f"PRF2_{nom}_graphique.png", dpi=300)

    # Afficher le graphique
    plt.show()

print("Les trois graphiques ont été enregistrés.")
