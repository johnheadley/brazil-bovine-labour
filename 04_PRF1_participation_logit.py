
import numpy as np
from pathlib import Path
import pandas as pd
import statsmodels.api as sm
import matplotlib.pyplot as plt
from scipy.special import expit

#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX
#Chargement des données
#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX

folder = Path(r"C:\Users\ansel\Downloads") #on indique à Python où se trouvent nos 14 fichiers : Path représente le chemin du dossier. r devant le texte permet de traiter les antislashs \ et folder mémorise ce chemin pour éviter de le réécrire.
years = range(2012, 2026) #On génère les années

# Variables nécessaires à la PRF 1
cols = ["V2009", "V2007", "UF", "V4013", "V1028"] #On creer la lsite python qui nous sert ensuite à la selection des varoables qui nous interesse
parts = {c: [] for c in ["year"] + cols} #Sert à créer un dictionnaire contenant une liste vide pour chaque variable (years et les cols)

for year in years: #Python répète le code situé à l'intérieur pour chaque année.
    with np.load(folder / f"pnadc_Q3_{year}.npz") as data: #On ouvre le fichier .npz correspondant à l'année en cours (c'est littéralement le nom du fichier : pnadc_Q3_{year}.npz)

        keep = (data["V2009"] >= 15) & (data["VD4002"] == 1) # Garder les personnes en EMPLOI de 15 ANS ou plus

        for c in cols: #2e boucle dans la boucle des années
            parts[c].append(data[c][keep]) #(de l'intéreieur à l'exterieur) On accede à la variable c prise de cols et on selectionne les vairables qui corresponde aux filtre précédant 15 ANS et en EMPLOI puis on stock ça dans le dictionnaire "part" qu'on a créée

        parts["year"].append(np.full(keep.sum(), year)) # On labelise juste tous les éléments de la sous boucle avec l'année correspondante de la 1er boucle donc on  ajoute une colonne indiquant l'année d'observation de chaque travailleur (np.full(longuer, valeur) creer une liste du nombre de valeur répondant au filtre 15 ans et en emploi et assigne l'année à ces valeur)

# Empiler les observations des 14 années
merged = {c: np.concatenate(parts[c]) for c in parts} # "for c in parts" On parcourt les clés du dictionnaire parts, "parts[c]" on récupère la liste contenant les 14 tableaux annuels de la variable c, "np.concatenate(parts[c])" on rassemble ces 14 tableaux en un seul grand tableau "{c: ...}" on crée un nouveau dictionnaire où chaque clé c contient le tableau fusionné.

np.savez_compressed(folder / "pnadc_merged_2012_2025.npz", **merged) #np.savez_compressed() crée un fichier .npz compressé contenant plusieurs tableaux NumPy. "**merged :"  récupère les paires clé-valeur du dictionnaire merged et transmet chaque tableau sous le nom de sa variable.

#VERIFICATION
print("Observations fusionnées :", len(merged["year"])) #le nombre total d'individus dans notre dataset fusionné.

df = pd.DataFrame(merged)

print("\nLes 5 premières lignes :")
print(df.head())

#On renomme les colonne comme on veut
df = df.rename(columns={ "V2009": "age", "V2007": "sex", "UF": "state", "V4013": "industry", "V1028": "weight"})
print(df.head())


#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX
#Préparatio ndes varaibles pour la PRF 1
#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX

#1. Conserver les observations valides : On vérifie que les variables nécessaires à notre Logit contiennent des valeurs exploitables.
df = df[
    df["sex"].isin([1, 2]) & #La méthode .isin([1, 2]) vérifie si le sexe possède l'un des deux codes valides 1 H 2 F (comme il est imbriqué dans un df[] les Flase sont drop)
    (df["state"] // 10).isin([1, 2, 3, 4, 5]) & #Nous souhaitons classer les travailleurs dans les cinq macro-régions brésiliennes. df["state"] contient le code de l'État (UF) - // 10 effectue une division entière par 10. - .isin([1, 2, 3, 4, 5]) vérifie que le résultat correspond à l'une des cinq régions.
    df["industry"].notna() & #.notna() vérifie que le secteur d'activité n'est pas manquant (NaN).
    (df["industry"] != 0) & #On exclu les observations dont le code sectoriel est égal à zéro car ça n'existe pas c'est des erruers
    (df["weight"] > 0) #Nous vérifions que le poids statistique est strictement positif.
].copy()

# 2. Construire les variables de la PRF 1
df["bovine"] = df["industry"].isin([1201, 10010]).astype(int) #On crée une nouvelle colonne bovine dans le df : df["industry"] récupère la colonne contenant les codes des secteurs d'activité. .isin([1201, 10010]) : vérifie si chaque individu travaille dans l'un des deux secteurs retenus (1201 : élevage bovin (upstream). 10010 : abattage et transformation (downstream)). .astype(int) : transforme les valeurs booléennes car varaible binaire pour a filiere bovine
df["age10"] = (df["age"] - 40) / 10 #On transforme l'âge de chaque individu, on le centre sur 40 et exprime l'écart a 40 en 10n d'années
df["age10_sq"] = df["age10"] ** 2 #On prend le carré pour capter les rendement décroissant de l'age, on est mpoins productif lorsque l'on vielli (relation non linéaire entre la proba de Bovien et age)
df["female"] = (df["sex"] == 2).astype(int) #Création de la variable femal binaire avec 1 pour une femme, .astype(int) : transforme True et False en 1 et 0.
df["region"] = (df["state"] // 10).astype(int) #On transforme les codes des États brésiliens en codes de macro-régions, les 15 devienne des 1 (Nord) les 20 des 2 (N-E), les 37 des 3 (SUD Est), les 45 des 4 (SUD) et les 50 des 5 (Centre Ouest)

# 3. Normaliser les poids pour donner le même poids total à chaque année
df["weight_model"] = (df["weight"] / df.groupby("year")["weight"].transform("sum")) * (len(df) / 14) #NOn divise le poids de chaque individu par la somme des poids de son année. La somme des poids normalisés vaut 1 pour chaque année. Puis on multiplie chaque poids normalisé par le nombre total d'individu divisé par le nombre d'année. Ce calcul définit le poids total que nous souhaitons attribuer à chaque année.

# 4. Garder uniquement les variables nécessaires
variables = ["year", "bovine", "age10", "age10_sq", "female", "region", "weight_model"]

df = df[variables]

# 5. Vérification
print(df.head()) #A quoi ça ressemble
print("Observations :", len(df)) #. Compter le nombre d'observations
print("Années :", df["year"].nunique()) #Compter le nombre d'années différentes
print("Part bovine pondérée :", 100 * np.average(df["bovine"], weights=df["weight_model"]), "%") #Calculer la part bovine pondérée : df["bovine"] récupère notre variable binaire, égale à 1 pour les travailleurs du périmètre bovin et 0 pour les autres. weights=df["weight_model"] : indique à NumPy d'utiliser nos poids normalisés. np.average(...) : calcule la moyenne pondérée de bovine. 100 * : transforme cette moyenne en pourcentage.

# 6. Sauvegarde
np.savez_compressed(folder / "PRF1_variables.npz", **{c: df[c].to_numpy() for c in df.columns})#Elle crée un dictionnaire associant à chaque nom de colonne son tableau NumPy. np.savez_compressed(...) : fc qui enregistre plusieurs tableaux NumPy dans un seul fichier compressé. "folder / "PRF1_variables.npz"" : où et sous quel nom enregistrer le fichier. "df[c].to_numpy()" : Récupère les valeurs de la colonne c et les transforme en tableau NumPy pour tout c dans columns


#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX
#PRF 1 : Probabilité de travailler dans le Bovin
#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# 1. Indicatrices régionales : Nord = référence
regions = pd.get_dummies(df["region"], prefix="region", drop_first=True, dtype=int) #pd.get_dummies(...) fc qui transforme chaque catégorie en une variable indicatrice, ici dans la colonne région de df, le préfixe permet de nommé les varaibles region_1(2 etc... et pas juste 1, 2 etc...) et on suppr le nord aussi

# 2. Indicatrices annuelles : 2012 = référence
annees = pd.get_dummies(df["year"], prefix="year", drop_first=True, dtype=int) #même chose mais on drop l'indicatrice de 2012 la 1er, le dtype permet de transformer l'indicatrice booleen (True False) en entier 1 ou 0

# 3. Matrice des variables explicatives
X = pd.concat([df[["age10", "age10_sq", "female"]], regions, annees], axis=1).astype(float) #On selectionne nos varaibles dasn df + celles que l'on a construite on les converti en décimaux et on utilise la fc pd.concat() qui assemble plusieurs DataFrames (axis=1 : on les assemble horizontalement, le colonnes cote à cote)
X = sm.add_constant(X) #On rajoute une premiere colonne de constante (1 partout)

# 4. On defini les autres varaibles que l'on va utilisé, laariable expliquée et les poids
y = df["bovine"]
w = df["weight_model"]

# 5. Estimer un seul Logit pondéré
model = sm.GLM(y, X, family=sm.families.Binomial(), freq_weights=w) #Stat model "sm", GLM =Generalized Linear Model, pour le fmailiy : notre y suit une distrib de Bernoulli, cas particulier de la famille binomiale. et on lui dit d'utiliser les poid dans w

result = model.fit(wls_method="qr") #.fit() lance l'algor d'optimisation qui cherche les coefs maximisant la log-vraisemblance pondérée.

# 6. Afficher le tableau de régression
p = result.pvalues

stars = np.select([p < 0.001, p < 0.01, p < 0.05, p < 0.1], ["***", "**", "*", "."], default="") #On créer une varaible qui contiendra les symboles de significativité de chaque coefs. np.select(conditions, choix, default) fc permettant de choisir une valeur en fonction de plusieurs conditions, défaut si aucune condition est respécté

table = pd.DataFrame({"Coefficient": result.params, "Erreur-type": result.bse, "p-value": p, "Significativité": stars}) #On créer un talbeau avec pd.DataFrame et on déf ses colonnes

print(table)


# 7. Sauvegarder le tableau
table.to_csv(folder / "PRF1_logit_resultats.csv")


#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# 8. Calculer les probabilités standardisées
#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# Sélectionner la population de référence de 2012
X_ref = X.loc[df["year"] == 2012].copy() #On récupere et stock tous les indicateurs des individus de 2012 (le .loc  garde que les tue de la condition)
w_ref = w.loc[df["year"] == 2012] #pareil pour les poids

# Identifier les colonnes des indicatrices annuelles
year_cols = [c for c in X.columns if c.startswith("year_")] #On récupére les noms de toutes les colonnes correspondant aux années dans notre matrice

resultats = []

for annee in range(2012, 2026):

    # Mettre toutes les indicatrices annuelles à zéro
    X_ref[year_cols] = 0.0 #year_cols contient les noms des 13 indicatrices annuelles : ["year_2013", "year_2014", ..., "year_2025"]

    # Activer l'indicatrice de l'année étudiée
    if annee != 2012: X_ref[f"year_{annee}"] = 1.0  #le f permet d'inserer la valeur d'une varaible dans du texte ici on emt 1 dans l'indicatrice d'année de l'année concernée

    # Prédire les probabilités individuelles
    proba = result.predict(X_ref) #result contient les coefficients estimés par notre Logit et .predict() utilise ces coefficients pour calculer les probabilités. X_ref : fournit les caractéristiques des travailleurs et l'année que nous venons d'activer.

    # Calculer la probabilité moyenne pondérée
    moyenne = np.average(proba, weights=w_ref)

    resultats.append([annee, 100 * moyenne])

# Construire le tableau annuel
bilan = pd.DataFrame(resultats, columns=["annee", "proba_ajustee_pct"])

# Variation en points de pourcentage par rapport à 2012
bilan["variation_points"] = (bilan["proba_ajustee_pct"] - bilan["proba_ajustee_pct"].iloc[0]) #.iloc[0] sert à récupérer la première valeur d'une colonne, ici la probabilité ajustée de 2012. en fait ici on soustrait donc la probabilité de 2012 à celle de chaque année.

print("\nProbabilités standardisées :") # le \n c'est le retour a la ligne
print(bilan.round(3).to_string(index=False)) #affiche le tableau bilan proprement dans le terminal, arrondie les valeur à 3 chiffres apres la virgule et trasforme le tableau en texte pour la propreté et False suppr la nuémrotation des linges

bilan.to_csv(folder / "PRF1_probabilites_annuelles.csv", index=False)


#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# 9. Graphiques
#XXXXXXXXXXXXXXXXXXXXXXXXXXXXX

#Graphique des probabilités standardisées

plt.figure(figsize=(10, 5))

plt.plot(bilan["annee"], bilan["proba_ajustee_pct"], marker="o")

plt.xlabel("Année")
plt.ylabel("Probabilité standardisée (%)")
plt.title("Évolution de la probabilité de travailler dans la filière bovine")

plt.xticks(bilan["annee"], rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(folder / "PRF1_probabilites.png", dpi=300)
plt.show()

#graphique PRF 1 : les variations de probabilité en points de pourcentage par rapport à 2012


# 11. Graphique des variations par rapport à 2012

plt.figure(figsize=(10, 5))

plt.bar(bilan["annee"], bilan["variation_points"])

# Ligne horizontale représentant l'absence de variation
plt.axhline(y=0, color="black", linewidth=1)

plt.xlabel("Année")
plt.ylabel("Variation en points de pourcentage")
plt.title("Évolution de la probabilité ajustée par rapport à 2012")

plt.xticks(bilan["annee"], rotation=45)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(folder / "PRF1_variations.png", dpi=300)
plt.show()

#####################################################################
# 12. Calcul des effets marginaux moyens (AME)
#####################################################################\subsection{Estimation du Logit}

# Réutiliser les coefficients du Logit déjà estimé
coef = result.params
eta = X @ coef #le predicteur

# 1. Effet moyen d'une année d'âge supplémentaire
age = df["age10"]

eta_age_plus = (eta + coef["age10"] * 0.1 + coef["age10_sq"] * ((age + 0.1)**2 - age**2)) #effet marginal  on a joute à la proba de base la varaition d'une unité divisé par 10 car elel est normalisé et le second terme c'est l'effet du terme au carré

ame_age = 100 * np.average(expit(eta_age_plus) - expit(eta), weights=w) #effer marginal mouyen

# 2. Effet moyen d'être une femme plutôt qu'un homme
eta_homme = eta - coef["female"] * df["female"] #on soustrait la contrivution féminine car l'effet est négatif (la contrivution c'est le coef)

ame_femme = 100 * np.average(expit(eta_homme + coef["female"]) - expit(eta_homme), weights=w)

# 3. Effets moyens des régions par rapport au Nord
coeff_regions = np.array([0, coef["region_2"], coef["region_3"], coef["region_4"], coef["region_5"]])

eta_nord = eta - coeff_regions[df["region"].to_numpy() - 1] #on soustrait a eta la contriution de chaque région du brésil pour calculer ce que vaudrait eta si tous les travailleurs habitaient dans le Nord du Brésil

lignes = [["Âge (+1 an)", ame_age], ["Femme (vs homme)", ame_femme]]

for r, nom in [(2, "Nord-Est"), (3, "Sud-Est"), (4, "Sud"), (5, "Centre-Ouest")]:
    ame = 100 * np.average(expit(eta_nord + coef[f"region_{r}"]) - expit(eta_nord), weights=w)
    lignes.append([nom + " (vs Nord)", ame])

# 4. Tableau final des AME
table_ame = pd.DataFrame(lignes, columns=["Variable", "AME (points de pourcentage)"])

print("\nEffets marginaux moyens :")
print(table_ame.round(4).to_string(index=False))

table_ame.to_csv(folder / "PRF1_effets_marginaux.csv", index=False)
