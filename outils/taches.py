"""
La liste des tâches du projet Réno-Prix, étape par étape.

Elle est utilisée par outils/creer_taches_github.py pour créer les tâches
("issues") dans GitHub et les ranger dans le tableau GitHub Projects.

Chaque tâche : étape, titre, description, fait (True si déjà terminée).
"""

ETAPES = {
    0: "Préparation",
    1: "Besoin",
    2: "Faisabilité",
    3: "Cahier des charges",
    4: "Architecture",
    5: "Organisation",
    6: "Données",
    7: "Analyse",
    8: "Tableau de bord",
    9: "Tests",
    10: "Mise en ligne",
    11: "Documentation",
    12: "Candidature",
}

TACHES = [
    # --- Déjà faites ---
    (0, "Installer Git, créer le dépôt GitHub et le .gitignore",
     "Dépôt relié à GitHub, .gitignore qui bloque données et secrets, premier commit.", True),
    (1, "Rédiger la page besoin",
     "Utilisateur, problème, objectif : docs/01_besoin.md.", True),
    (2, "Télécharger un échantillon DVF et DPE",
     "Script src/telecharger_echantillon.py (département 44, ventes 2024).", True),
    (2, "Vérifier la qualité et les licences des données",
     "Script src/verifier_qualite.py et docs/02_faisabilite.md.", True),
    (2, "Tester la liaison entre ventes et DPE",
     "Script src/tester_liaison.py : taux de liaison et contrôle par le numéro de rue.", True),
    (3, "Rédiger le cahier des charges",
     "Règles R1 à R7 et critères A1 à A8 : docs/03_cahier_des_charges.md.", True),
    (4, "Rédiger l'architecture",
     "Schéma et rôle des outils : docs/04_architecture.md.", True),
    (5, "Créer la liste des tâches dans GitHub Projects",
     "Tâches créées par outils/creer_taches_github.py, page docs/05_organisation.md.", True),

    # --- Étape 6 : données ---
    (6, "Télécharger les ventes DVF 2022 à 2025 du 44",
     "Adapter le script de téléchargement à plusieurs années.", False),
    (6, "Installer dbt-duckdb et créer le projet dbt",
     "Dossier dbt/, profil DuckDB sans mot de passe, première exécution de dbt.", False),
    (6, "Écrire les modèles staging DVF et DPE",
     "Renommer, typer, garder les colonnes utiles.", False),
    (6, "Écrire le modèle des ventes (une ligne par vente)",
     "Règles R1 et R2 du cahier des charges : regrouper par id_mutation, exclusions.", False),
    (6, "Écrire le modèle de liaison vente-DPE",
     "Règle R3. Choisir la règle qui atteint au moins 80 % de numéros identiques (critère A5).", False),
    (6, "Écrire le modèle des écarts par commune",
     "Règles R4 à R7 : médianes, écart en %, seuil de 10 ventes, classement.", False),
    (6, "Récupérer la position des communes",
     "Vérifier la licence de geo.api.gouv.fr avant de l'utiliser.", False),

    # --- Étape 7 : analyse ---
    (7, "Mesurer le nombre de communes classées",
     "Combien de communes passent le seuil de 10 ventes de chaque côté ?", False),
    (7, "Analyser les écarts et rédiger les résultats",
     "Maisons et appartements séparément. Rappeler qu'un écart n'est pas une cause.", False),
    (7, "Calculer une fourchette d'incertitude (bootstrap)",
     "Exigence DEVRAIT du cahier des charges.", False),

    # --- Étape 8 : tableau de bord ---
    (8, "Créer l'application Streamlit avec filtres et tableau",
     "Filtres département et type de bien, tableau de classement avec le nombre de ventes.", False),
    (8, "Ajouter la carte des communes",
     "Communes colorées selon l'écart de prix.", False),
    (8, "Ajouter l'avertissement et les sources",
     "« Un écart de prix ne prouve pas que la rénovation en est la cause » (critère A6).", False),

    # --- Étape 9 : tests ---
    (9, "Écrire les tests dbt",
     "Unicité des ventes (A1), seuil minimum de ventes (A2).", False),
    (9, "Écrire les tests Python sur un mini jeu de données",
     "Pas d'adresse dans les tables du tableau de bord (A3), chiffres affichés exacts (A4).", False),
    (9, "Lancer les tests avec GitHub Actions à chaque push",
     "Critère A8.", False),

    # --- Étape 10 : mise en ligne ---
    (10, "Vérifier l'hébergeur gratuit et la non-indexation",
     "Règle DVF : pas d'indexation par les moteurs de recherche.", False),
    (10, "Publier la démo et ajouter le lien au README",
     "Critère A7.", False),

    # --- Étape 11 : documentation ---
    (11, "Écrire le README final",
     "Captures d'écran, résultats, limites, commandes pour tout refaire.", False),

    # --- Étape 12 : candidature ---
    (12, "Préparer la candidature",
     "3 lignes de CV, un post LinkedIn, 10 questions d'entretien.", False),

    # --- Plus tard ---
    (6, "Étendre au Nord (59) et au Rhône (69)",
     "Exigence DEVRAIT : relancer la même chaîne en changeant le département.", False),
]
