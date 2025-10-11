
import streamlit as st
import os
import json
from datetime import time

days = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'employees.json')
SHIFTS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'shifts.json')

st.set_page_config(page_title="MAEVA Restaurant Scheduler", layout="wide")
st.title("MAEVA - Gestion des employés et planning")
st.info(f"Chemin du fichier employés utilisé : {DATA_PATH}")

page = st.sidebar.selectbox(
    "Navigation",
    [
        "Accueil (Ajouter un employé)",
        "Liste des employés",
        "Gestion des shifts",
        "Planning optimal",
        "Gestion des congés",
        "Export PDF/Excel",
        "Fiche de paie",
        "Diagnostics"
        ]
    )

# Les blocs if page == ... doivent suivre ici

if page == "Fiche de paie":
    st.title("Générer une fiche de paie")
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            employees = json.load(f)
        emp_names = [emp["name"] for emp in employees]
        emp_select = st.selectbox("Sélectionner un employé", emp_names)
        emp = next((e for e in employees if e["name"] == emp_select), None)
        mois = st.selectbox("Mois", ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"])
        annee = st.number_input("Année", min_value=2020, max_value=2100, value=2025)
        if emp:
            st.subheader(f"Fiche de paie pour {emp['name']} - {mois} {annee}")
            salaire_brut = emp.get("salaire_horaire",0)*emp.get("heures_mois",0) + emp.get("primes",0)
            avs = salaire_brut * emp.get("deduction_avs",0)/100
            lpp = salaire_brut * emp.get("deduction_lpp",0)/100
            ac = salaire_brut * emp.get("deduction_ac",0)/100
            impots = salaire_brut * emp.get("impots_source",0)/100
            salaire_net = salaire_brut - avs - lpp - ac - impots
            st.write(f"Salaire brut : {salaire_brut:.2f} CHF")
            st.write(f"Déduction AVS : {avs:.2f} CHF")
            st.write(f"Déduction LPP : {lpp:.2f} CHF")
            st.write(f"Déduction AC : {ac:.2f} CHF")
            st.write(f"Impôt à la source : {impots:.2f} CHF")
            st.write(f"Salaire net : {salaire_net:.2f} CHF")
            st.write(f"IBAN : {emp.get('iban','')}")
            if st.button("Exporter la fiche de paie en PDF"):
                from fpdf import FPDF
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                pdf.cell(200, 10, txt=f"Fiche de paie - {emp['name']} - {mois} {annee}", ln=True, align='C')
                pdf.cell(200, 10, txt=f"Salaire brut : {salaire_brut:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction AVS : {avs:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction LPP : {lpp:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction AC : {ac:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Impôt à la source : {impots:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Salaire net : {salaire_net:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"IBAN : {emp.get('iban','')}", ln=True)
                export_dir = os.path.join(PROJECT_ROOT, 'data', 'exports')
                if not os.path.exists(export_dir):
                    os.makedirs(export_dir)
                filename = f"fiche_paie_{emp['id']}_{annee}_{mois}.pdf"
                pdf_path = os.path.join(export_dir, filename)
                pdf.output(pdf_path)
                st.success(f"Fiche de paie exportée dans {pdf_path}")

# --- Gestion des congés ---
if page == "Gestion des congés":
    st.subheader("Gestion des congés et jours à récupérer")
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            employees = json.load(f)
        import pandas as pd
        rows = []
        for emp in employees:
            rows.append({
                "Nom": emp["name"],
                "Congés payés restants": emp.get("conges_payes", 35),
                "Congés payés/mois": emp.get("conges_payes_mois", 2.92),
                "Jours fériés travaillés": ", ".join(emp.get("jours_feries_travailles", []))
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True)
        st.info("Pour chaque salarié, vous pouvez visualiser le compteur de congés payés et les jours fériés travaillés à récupérer.")
    else:
        st.info("Fichier employés non trouvé.")
# --- Gestion des shifts ---
if page == "Gestion des shifts":
    st.caption("Le nombre de personnes indiqué s'applique à chaque département sélectionné. Si vous sélectionnez plusieurs départements, ce nombre sera utilisé pour chacun.")
    st.title("Gestion des shifts")
    days = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
    departements = ["Service", "Cuisinier", "Pizzaiolo", "Plonge", "Nettoyage"]
    # Ajout d'un shift
    st.subheader("Ajouter des shifts")
    planning_start_date = st.date_input("Date de début du planning", key="planning_start_date")
    mode = st.radio("Type de planning", ["Hebdomadaire", "Mensuel"], horizontal=True)
    nb_semaines = 4 if mode == "Mensuel" else 1
    services = ["Midi", "Soir"]
    selected_service = st.selectbox("Service", options=services, key="service_select")
    selected_days = st.multiselect("Jours", options=list(enumerate(days)), format_func=lambda x: x[1])
    selected_departements = st.multiselect("Départements", options=departements)
    heures = [time(h,0) for h in range(7,24)] + [time(0,0)]
    start = st.selectbox("Heure de début", options=heures, format_func=lambda t: t.strftime("%H:%M"), index=0, key="shift_start")
    end = st.selectbox("Heure de fin", options=heures, format_func=lambda t: t.strftime("%H:%M"), index=5, key="shift_end")
    nb_personnes = st.number_input("Nombre de personnes par département", min_value=1, value=1)
    if st.button("Ajouter les shifts"):
        if not selected_days or not selected_departements or not planning_start_date:
            st.warning("Veuillez sélectionner au moins un jour, un département et une date de début.")
        else:
            import datetime
            if os.path.exists(SHIFTS_PATH):
                with open(SHIFTS_PATH, "r", encoding="utf-8") as f:
                    shifts = json.load(f)
            else:
                shifts = []
            count = 0
            for semaine in range(nb_semaines):
                semaine_start = planning_start_date + datetime.timedelta(days=semaine*7)
                for day in selected_days:
                    for dept in selected_departements:
                        shift_date = semaine_start + datetime.timedelta(days=day[0])
                        date_str = shift_date.strftime("%Y-%m-%d")
                        shift = {
                            "day": day[0],
                            "date": date_str,
                            "semaine": semaine+1,
                            "service": selected_service,
                            "start": start.strftime("%H:%M"),
                            "end": end.strftime("%H:%M"),
                            "departement": dept,
                            "nb_personnes": nb_personnes
                        }
                        shifts.append(shift)
                        count += 1
            with open(SHIFTS_PATH, "w", encoding="utf-8") as f:
                json.dump(shifts, f, ensure_ascii=False, indent=2)
            st.success(f"{count} shift(s) ajouté(s) !")
            st.rerun()
    # Affichage et suppression des shifts
    st.subheader("Liste des shifts")
    if os.path.exists(SHIFTS_PATH):
        with open(SHIFTS_PATH, "r", encoding="utf-8") as f:
            shifts = json.load(f)
        if shifts:
            jours_feries_genevois = [
                "2025-01-01", "2025-01-02", "2025-03-19", "2025-04-18", "2025-04-21", "2025-05-01", "2025-05-29", "2025-06-09", "2025-08-01", "2025-09-07", "2025-12-25", "2025-12-31"
            ]
            import pandas as pd
            from collections import defaultdict
            # Regroup shifts by (departement, start, end, nombre)
            grouped = defaultdict(list)
            for s in shifts:
                key = (s.get("departement", ""), s["start"], s["end"], s.get("nb_personnes", ""))
                grouped[key].append((s["day"], s.get("date", ""), s.get("semaine", 1)))
            rows = []
            for (dept, start, end, nombre), day_date_list in grouped.items():
                jours = [days[i] for i, _, _ in day_date_list]
                dates = [d for _, d, _ in day_date_list]
                semaines = [str(s) for _, _, s in day_date_list]
                if len(jours) == 7:
                    jour = "Lun-Dim"
                else:
                    jour = ", ".join(jours)
                date_str = ", ".join(dates)
                semaine_str = ", ".join(sorted(set(semaines)))
                feries = [d for d in dates if d in jours_feries_genevois]
                rows.append({
                    "Semaine(s)": semaine_str,
                    "Jour": jour,
                    "Date(s)": date_str,
                    "Département": dept,
                    "Début": start,
                    "Fin": end,
                    "Nombre": nombre,
                    "Jour férié": ", ".join(feries) if feries else ""
                })
            df_shifts = pd.DataFrame(rows)
            st.dataframe(df_shifts, use_container_width=True)
            to_delete = st.multiselect("Sélectionner les shifts à supprimer", [f"{days[s['day']]} {s['start']}-{s['end']}" for s in shifts], key="delete_shifts")
            if st.button("Supprimer les shifts sélectionnés") and to_delete:
                new_shifts = [s for s in shifts if f"{days[s['day']]} {s['start']}-{s['end']}" not in to_delete]
                with open(SHIFTS_PATH, "w", encoding="utf-8") as f:
                    json.dump(new_shifts, f, ensure_ascii=False, indent=2)
                st.success(f"{len(to_delete)} shift(s) supprimé(s) !")
                st.rerun()
        else:
            st.info("Aucun shift enregistré.")
    else:
        st.info("Fichier shifts non trouvé.")

# --- Ajout d'un employé ---
if page == "Accueil (Ajouter un employé)":
    st.subheader("Informations pour la fiche de paie")
    iban = st.text_input("IBAN")
    taux_activite = st.number_input("Taux d'activité (%)", min_value=0, max_value=100, value=100)
    salaire_horaire = st.number_input("Salaire horaire (CHF)", min_value=0.0, value=0.0)
    heures_mois = st.number_input("Nombre d'heures travaillées ce mois", min_value=0.0, value=0.0)
    primes = st.number_input("Primes/Indemnités (CHF)", min_value=0.0, value=0.0)
    deduction_avs = st.number_input("Déduction AVS (%)", min_value=0.0, max_value=10.0, value=5.3)
    deduction_lpp = st.number_input("Déduction LPP (%)", min_value=0.0, max_value=10.0, value=7.0)
    deduction_ac = st.number_input("Déduction AC (%)", min_value=0.0, max_value=5.0, value=1.1)
    impots_source = st.number_input("Impôt à la source (%)", min_value=0.0, max_value=30.0, value=0.0)
    nom = st.text_input("Nom")
    prenom = st.text_input("Prénom")
    adresse = st.text_input("Adresse")
    # Ajout upload documents (recto/verso)
    # Bloc d'upload documents déplacé ici, juste après identité
    telephone = st.text_input("Numéro de téléphone")
    nom = st.text_input("Nom")
    prenom = st.text_input("Prénom")
    adresse = st.text_input("Adresse")
    telephone = st.text_input("Numéro de téléphone")
    email = st.text_input("E-mail")
    statut = st.selectbox("Statut familial", ["Célibataire", "Marié(e)", "Enfants", "Autre"])
    nationalites = [
        "Afghan", "Albanais", "Algérien", "Allemand", "Américain", "Andorran", "Angolais", "Antiguais", "Argentin", "Arménien", "Australien", "Autrichien", "Azerbaïdjanais", "Bahaméen", "Bahreïni", "Bangladais", "Barbadien", "Belge", "Bélizien", "Béninois", "Bhoutanais", "Biélorusse", "Birman", "Bolivien", "Bosnien", "Botswanais", "Brésilien", "Britannique", "Brunéien", "Bulgare", "Burkinabé", "Burundais", "Cambodgien", "Camerounais", "Canadien", "Capverdien", "Centrafricain", "Chilien", "Chinois", "Chypriote", "Colombien", "Comorien", "Congolais", "Costaricien", "Croate", "Cubain", "Danois", "Djiboutien", "Dominicain", "Dominicain (République)", "Égyptien", "Émirati", "Équatorien", "Érythréen", "Espagnol", "Estonien", "Éthiopien", "Fidjien", "Finlandais", "Français", "Gabonais", "Gambien", "Géorgien", "Ghanéen", "Grec", "Grenadien", "Guatémaltèque", "Guinéen", "Guinéen-Bissau", "Guyanais", "Haïtien", "Hondurien", "Hongrois", "Indien", "Indonésien", "Irakien", "Iranien", "Irlandais", "Islandais", "Israélien", "Italien", "Ivoirien", "Jamaïcain", "Japonais", "Jordanien", "Kazakh", "Kényan", "Kirghize", "Kiribatien", "Koweïtien", "Laotien", "Letton", "Libanais", "Libérien", "Libyen", "Liechtensteinois", "Lituanien", "Luxembourgeois", "Macédonien", "Malaisien", "Malawite", "Maldivien", "Malien", "Maltais", "Marocain", "Marshallais", "Mauricien", "Mauritanien", "Mexicain", "Micronésien", "Moldave", "Monégasque", "Mongol", "Monténégrin", "Mozambicain", "Namibien", "Nauruan", "Néerlandais", "Néo-Zélandais", "Népali", "Nicaraguayen", "Nigérien", "Nigérian", "Norvégien", "Omanais", "Ougandais", "Ouzbek", "Pakistanais", "Palaosien", "Palestinien", "Panaméen", "Papouan", "Paraguayen", "Péruvien", "Philippin", "Polonais", "Portoricain", "Portugais", "Qatari", "Roumain", "Russe", "Rwandais", "Saint-Lucien", "Saint-Marinais", "Saint-Vincentais", "Salomonais", "Salvadorien", "Samoan", "Sénégalais", "Serbe", "Seychellois", "Sierra-Léonais", "Singapourien", "Slovaque", "Slovène", "Somalien", "Soudanais", "Sri-Lankais", "Suédois", "Suisse", "Surinamien", "Swazi", "Syriens", "Tadjik", "Tanzanien", "Tchadien", "Tchèque", "Thaïlandais", "Timorais", "Togolais", "Tongien", "Trinidadien", "Tunisien", "Turc", "Turkmène", "Tuvaluan", "Ukrainien", "Uruguayen", "Vanuatais", "Vénézuélien", "Vietnamien", "Yéménite", "Zambien", "Zimbabwéen"
    ]
if page == "Fiche de paie":
    st.title("Générer une fiche de paie")
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            employees = json.load(f)
        emp_names = [emp["name"] for emp in employees]
        emp_select = st.selectbox("Sélectionner un employé", emp_names)
        emp = next((e for e in employees if e["name"] == emp_select), None)
        mois = st.selectbox("Mois", ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"])
        annee = st.number_input("Année", min_value=2020, max_value=2100, value=2025)
        if emp:
            st.subheader(f"Fiche de paie pour {emp['name']} - {mois} {annee}")
            salaire_brut = emp.get("salaire_horaire",0)*emp.get("heures_mois",0) + emp.get("primes",0)
            avs = salaire_brut * emp.get("deduction_avs",0)/100
            lpp = salaire_brut * emp.get("deduction_lpp",0)/100
            ac = salaire_brut * emp.get("deduction_ac",0)/100
            impots = salaire_brut * emp.get("impots_source",0)/100
            salaire_net = salaire_brut - avs - lpp - ac - impots
            st.write(f"Salaire brut : {salaire_brut:.2f} CHF")
            st.write(f"Déduction AVS : {avs:.2f} CHF")
            st.write(f"Déduction LPP : {lpp:.2f} CHF")
            st.write(f"Déduction AC : {ac:.2f} CHF")
            st.write(f"Impôt à la source : {impots:.2f} CHF")
            st.write(f"Salaire net : {salaire_net:.2f} CHF")
            st.write(f"IBAN : {emp.get('iban','')}")
            if st.button("Exporter la fiche de paie en PDF"):
                from fpdf import FPDF
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                pdf.cell(200, 10, txt=f"Fiche de paie - {emp['name']} - {mois} {annee}", ln=True, align='C')
                pdf.cell(200, 10, txt=f"Salaire brut : {salaire_brut:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction AVS : {avs:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction LPP : {lpp:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Déduction AC : {ac:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Impôt à la source : {impots:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"Salaire net : {salaire_net:.2f} CHF", ln=True)
                pdf.cell(200, 10, txt=f"IBAN : {emp.get('iban','')}", ln=True)
                export_dir = os.path.join(PROJECT_ROOT, 'data', 'exports')
                if not os.path.exists(export_dir):
                    os.makedirs(export_dir)
                filename = f"fiche_paie_{emp['id']}_{annee}_{mois}.pdf"
                pdf_path = os.path.join(export_dir, filename)
                pdf.output(pdf_path)
                st.success(f"Fiche de paie exportée dans {pdf_path}")
    nationalite = st.selectbox("Nationalité", options=nationalites, index=nationalites.index("Suisse") if "Suisse" in nationalites else 0)
    permis = ""
    permis_options = ["Permis B", "Permis C", "Permis G", "Permis L", "Permis F", "Permis N", "Permis S"]
    if nationalite and nationalite.lower() != "suisse":
        permis = st.selectbox("Type de permis (obligatoire)", permis_options)
    else:
        permis = st.text_input("Type de permis (optionnel)")
    num_avs = st.text_input("Numéro AVS")
    date_naissance = st.date_input("Date de naissance")
    # Ajout upload documents (recto/verso) juste après identité
    st.subheader("Documents à joindre")
    doc_ident_recto = st.file_uploader("Pièce d'identité - Recto", type=["pdf", "jpg", "jpeg", "png"], key="ident_recto")
    doc_ident_verso = st.file_uploader("Pièce d'identité - Verso", type=["pdf", "jpg", "jpeg", "png"], key="ident_verso")
    doc_avs_recto = st.file_uploader("Carte AVS - Recto", type=["pdf", "jpg", "jpeg", "png"], key="avs_recto")
    doc_avs_verso = st.file_uploader("Carte AVS - Verso", type=["pdf", "jpg", "jpeg", "png"], key="avs_verso")
    metiers = ["Service", "Cuisinier", "Pizzaiolo", "Plonge", "Nettoyage"]
    roles = st.multiselect("Métiers", options=metiers)
    max_hours = st.number_input("Heures max/semaine", min_value=1.0, max_value=60.0, value=42.0)
    min_rest = st.number_input("Repos min. entre shifts (h)", min_value=0.0, max_value=24.0, value=4.0)
    hourly_cost = st.number_input("Coût horaire (CHF)", min_value=0.0, value=0.0)
    days = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
    st.subheader("Disponibilités")
    st.subheader("Congés et vacances")
    jours_conges = st.multiselect("Jours de congé récurrents", days, key="jours_conges")
    vacances = st.date_input("Vacances (sélectionner une période)", [], key="vacances")
    if st.button("Ajouter l'employé"):
        # Calcul du nombre de congés payés selon l'âge
        from datetime import date
        age = None
        if date_naissance:
            today = date.today()
            age = today.year - date_naissance.year - ((today.month, today.day) < (date_naissance.month, date_naissance.day))
        conges_payes = 42 if age and age >= 60 else 35
        if nationalite and nationalite.lower() != "suisse" and not permis:
            st.error("Le type de permis est obligatoire pour les non-suisses.")
            st.stop()
            emp_id = f"{nom.lower()}_{prenom.lower()}"
            doc_dir = os.path.join(PROJECT_ROOT, "data", "documents", emp_id)
            if not os.path.exists(doc_dir):
                os.makedirs(doc_dir)
            doc_paths = {}
            def save_doc(file, label):
                if file:
                    ext = file.name.split('.')[-1]
                    path = os.path.join(doc_dir, f"{label}.{ext}")
                    with open(path, "wb") as f:
                        f.write(file.getbuffer())
                    return path
                return ""
            doc_paths["ident_recto"] = save_doc(doc_ident_recto, "ident_recto")
            doc_paths["ident_verso"] = save_doc(doc_ident_verso, "ident_verso")
            doc_paths["avs_recto"] = save_doc(doc_avs_recto, "avs_recto")
            doc_paths["avs_verso"] = save_doc(doc_avs_verso, "avs_verso")
            emp = {
                "id": emp_id,
                "name": f"{prenom} {nom}",
                "adresse": adresse,
                "telephone": telephone,
                "email": email,
                "statut": statut,
                "nationalite": nationalite,
                "permis": permis,
                "num_avs": num_avs,
                "date_naissance": str(date_naissance),
                "roles": roles,
                "max_hours_per_week": max_hours,
                "min_rest_hours": min_rest,
                "availability": availability,
                "vacations": [days.index(j) for j in jours_conges],
                "holidays": [str(d) for d in vacances] if vacances else [],
                "hourly_cost": hourly_cost,
                "breaks": [
                    {"type": "déjeuner", "start": "12:00", "end": "12:30"},
                    {"type": "diner", "start": "19:00", "end": "19:30"}
                ],
                "conges_payes": conges_payes,
                "conges_payes_mois": round(conges_payes/12,2),
                "jours_feries_travailles": [],
                "documents": doc_paths,
                "iban": iban,
                "taux_activite": taux_activite,
                "salaire_horaire": salaire_horaire,
                "heures_mois": heures_mois,
                "primes": primes,
                "deduction_avs": deduction_avs,
                "deduction_lpp": deduction_lpp,
                "deduction_ac": deduction_ac,
                "impots_source": impots_source
            }
        if os.path.exists(DATA_PATH):
            with open(DATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = []
        data.append(emp)
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        st.success("Employé ajouté !")
        st.rerun()

# --- Liste des employés ---
if page == "Liste des employés":
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data:
            import pandas as pd
            st.subheader("Liste des employés et édition")
            for idx, emp in enumerate(data):
                with st.expander(f"{emp['name']} ({emp['id']})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        emp['name'] = st.text_input("Nom complet", value=emp.get('name',''), key=f"name_{idx}")
                        emp['adresse'] = st.text_input("Adresse", value=emp.get('adresse',''), key=f"adresse_{idx}")
                        emp['telephone'] = st.text_input("Téléphone", value=emp.get('telephone',''), key=f"tel_{idx}")
                        emp['email'] = st.text_input("E-mail", value=emp.get('email',''), key=f"email_{idx}")
                        emp['statut'] = st.text_input("Statut familial", value=emp.get('statut',''), key=f"statut_{idx}")
                        emp['nationalite'] = st.text_input("Nationalité", value=emp.get('nationalite',''), key=f"nat_{idx}")
                        emp['permis'] = st.text_input("Permis", value=emp.get('permis',''), key=f"permis_{idx}")
                        emp['num_avs'] = st.text_input("Numéro AVS", value=emp.get('num_avs',''), key=f"avs_{idx}")
                        emp['date_naissance'] = st.text_input("Date de naissance", value=emp.get('date_naissance',''), key=f"naiss_{idx}")
                    with col2:
                        emp['roles'] = st.text_input("Métiers", value=", ".join(emp.get('roles',[])), key=f"roles_{idx}").split(',')
                        emp['max_hours_per_week'] = st.number_input("Heures max/semaine", min_value=1.0, max_value=60.0, value=float(emp.get('max_hours_per_week',42)), key=f"maxh_{idx}")
                        emp['min_rest_hours'] = st.number_input("Repos min. entre shifts (h)", min_value=0.0, max_value=24.0, value=float(emp.get('min_rest_hours',4)), key=f"minrest_{idx}")
                        emp['hourly_cost'] = st.number_input("Coût horaire (CHF)", min_value=0.0, value=float(emp.get('hourly_cost',0)), key=f"cout_{idx}")
                        # Gestion des congés
                        st.markdown("**Congés**")
                        emp['conges_payes'] = st.number_input("Jours de congés payés (solde)", min_value=0, max_value=42, value=int(emp.get('conges_payes',25)), key=f"conges_{idx}")
                        emp['conges_payes_mois'] = round(emp['conges_payes']/12,2)
                        emp['vacations'] = st.text_input("Jours de congé récurrents (0=Lun,1=Mar,...)", value=", ".join([str(j) for j in emp.get('vacations',[])]), key=f"vac_{idx}")
                        emp['holidays'] = st.text_input("Vacances (dates)", value=", ".join(emp.get('holidays',[])), key=f"hol_{idx}").split(',')
                        st.info(f"Solde de congés (1er janv - 31 déc) : {emp['conges_payes']} jours")
                    col3, col4 = st.columns([1,1])
                    with col3:
                        if st.button(f"Enregistrer les modifications", key=f"save_{idx}"):
                            data[idx] = emp
                            with open(DATA_PATH, "w", encoding="utf-8") as f:
                                json.dump(data, f, ensure_ascii=False, indent=2)
                            st.success("Modifications enregistrées !")
                            st.rerun()
                    with col4:
                        if st.button(f"Supprimer cet employé", key=f"del_{idx}"):
                            data.pop(idx)
                            with open(DATA_PATH, "w", encoding="utf-8") as f:
                                json.dump(data, f, ensure_ascii=False, indent=2)
                            st.success("Employé supprimé !")
                            st.rerun()
        else:
            st.info("Aucun employé enregistré.")
    else:
        st.info("Fichier employés non trouvé.")

# --- Planning optimal ---
if page == "Planning optimal":
    st.subheader("Génération du planning optimal")
    def generate_simple_schedule(employees, shifts):
        import datetime
        planning = []
        unfilled = []
        work_time = {}
        emp_assignments = {}
        # Pour chaque shift, on attribue une pause non simultanée par service
        service_pause_slots = {}  # (date, service) -> liste des créneaux de pause déjà pris
        for shift in shifts:
            assigned = False
            shift_start = datetime.datetime.strptime(shift['start'], "%H:%M")
            shift_end = datetime.datetime.strptime(shift['end'], "%H:%M")
            shift_duration = (shift_end - shift_start).total_seconds() / 3600
            # Plages de pause possibles uniquement selon les heures
            pause = 0.5  # 30 min par défaut
            pause_start = None
            pause_end = None
            shift_date = shift.get('date', '')
            pause_possible = True
            # Pause possible uniquement après 2h de travail et pas sur la dernière heure
            min_pause_time = shift_start + datetime.timedelta(hours=2)
            max_pause_time = shift_end - datetime.timedelta(hours=1, minutes=30)
            pause_possible = False
            if min_pause_time < max_pause_time:
                pause_start = min_pause_time
                pause_end = pause_start + datetime.timedelta(minutes=30)
                if pause_end <= shift_end:
                    pause_possible = True
            else:
                pause_start = None
                pause_end = None
            max_daily = 8.67
            for emp in employees:
                emp_id = emp['id']
                shift_service = shift.get('service', '')
                shift_start_str = shift['start']
                shift_end_str = shift['end']
                if (emp_id, shift_date) not in work_time:
                    work_time[(emp_id, shift_date)] = 0.0
                assign_key = (emp_id, shift_date, shift_service, shift_start_str, shift_end_str)
                if emp_assignments.get(assign_key, False):
                    continue
                for av in emp.get('availability', []):
                    if av['day'] == shift['day'] and av['start'] <= shift['start'] and av['end'] >= shift['end']:
                        total_work = work_time[(emp_id, shift_date)] + (shift_duration - (pause if pause_possible else 0))
                        # Pause non simultanée : on vérifie le créneau pour le service/date
                        pause_slot_key = (shift_date, shift_service)
                        if pause_possible and pause_start and pause_end:
                            taken_slots = service_pause_slots.get(pause_slot_key, [])
                            overlap = any(
                                (max(pause_start, slot[0]) < min(pause_end, slot[1]))
                                for slot in taken_slots
                            )
                            if overlap:
                                continue
                        if total_work <= max_daily:
                            planning.append({
                                'shift': shift,
                                'employee': emp['name'],
                                'pause': pause if pause_possible else 0,
                                'pause_start': pause_start.strftime("%H:%M") if pause_start and pause_possible else "",
                                'pause_end': pause_end.strftime("%H:%M") if pause_end and pause_possible else ""
                            })
                            work_time[(emp_id, shift_date)] += (shift_duration - (pause if pause_possible else 0))
                            emp_assignments[assign_key] = True
                            if pause_possible and pause_start and pause_end:
                                service_pause_slots.setdefault(pause_slot_key, []).append((pause_start, pause_end))
                            assigned = True
                            break
                if assigned:
                    break
            if not assigned:
                unfilled.append(shift)
        diagnostic = None
        if unfilled:
            diagnostic = f"Shifts non pourvus ou dépassent la limite légale : {len(unfilled)}"
        return planning, diagnostic
    import pandas as pd
    from collections import defaultdict
    if os.path.exists(DATA_PATH) and os.path.exists(SHIFTS_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            employees = json.load(f)
        with open(SHIFTS_PATH, "r", encoding="utf-8") as f:
            shifts = json.load(f)
        if employees and shifts:
            def show_planning_table(planning, title):
                # Regroup by shift (day, dept, start, end, nombre)
                jours_feries_genevois = [
                    "2025-01-01", "2025-01-02", "2025-03-19", "2025-04-18", "2025-04-21", "2025-05-01", "2025-05-29", "2025-06-09", "2025-08-01", "2025-09-07", "2025-12-25", "2025-12-31"
                ]
                grouped = defaultdict(list)
                # Regrouper tous les shifts d'un employé sur un jour en une seule ligne
                for entry in planning:
                    s = entry['shift']
                    pause_start = entry.get('pause_start', '')
                    pause_end = entry.get('pause_end', '')
                    key = (s.get('date', ''), s.get('semaine', 1), s.get('departement', ''), entry['employee'])
                    grouped[key].append((s['start'], s['end'], pause_start, pause_end, s.get('nb_personnes', '')))
                rows = []
                for (date, semaine, dept, emp), vals in grouped.items():
                    feries = date if date in jours_feries_genevois else ""
                    # Fusionne tous les shifts du jour pour l'employé
                    h_start = min([v[0] for v in vals])
                    h_end = max([v[1] for v in vals])
                    # Prend la première pause possible du jour
                    pause_start = next((v[2] for v in vals if v[2]), "")
                    pause_end = next((v[3] for v in vals if v[3]), "")
                    nombre = vals[0][4]
                    rows.append({
                        "Semaine": semaine,
                        "Date": date,
                        "Département": dept,
                        "Employé": emp,
                        "Heure début service": h_start,
                        "Heure fin service": h_end,
                        "Heure début pause": pause_start,
                        "Heure fin pause": pause_end,
                        "Nombre": nombre,
                        "Jour férié": feries
                    })
                df = pd.DataFrame(rows)
                st.write(title)
                st.dataframe(df, use_container_width=True)
            col1, col2, col3 = st.columns(3)
            with col1:
                selected_date = st.date_input("Date du planning journalier", key="planning_jour")
                if st.button("Générer planning journalier"):
                    date_str = selected_date.strftime("%Y-%m-%d")
                    daily_shifts = [s for s in shifts if s.get("date","") == date_str]
                    planning, diagnostic = generate_simple_schedule(employees, daily_shifts)
                    show_planning_table(planning, f"## Planning journalier ({date_str})")
                    if diagnostic:
                        st.warning(diagnostic)
            with col2:
                if st.button("Générer planning hebdomadaire"):
                    planning, diagnostic = generate_simple_schedule(employees, shifts)
                    show_planning_table(planning, "## Planning hebdomadaire")
                    if diagnostic:
                        st.warning(diagnostic)
            with col3:
                if st.button("Générer planning mensuel"):
                    st.write("## Planning mensuel (4 semaines)")
                    for week in range(1, 5):
                        st.write(f"### Semaine {week}")
                        planning, diagnostic = generate_simple_schedule(employees, shifts)
                        show_planning_table(planning, "")
                        if diagnostic:
                            st.warning(f"Semaine {week}: {diagnostic}")
        else:
            st.info("Ajoutez des employés et des shifts pour générer le planning.")
    else:
        st.info("Fichiers employés ou shifts non trouvés.")

# --- Export PDF/Excel ---
if page == "Export PDF/Excel":
    st.subheader("Export du planning")
    import pandas as pd
    from fpdf import FPDF
    import openpyxl
    export_dir = os.path.join(PROJECT_ROOT, 'data', 'exports')
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
    # Génération et export
    if os.path.exists(DATA_PATH) and os.path.exists(SHIFTS_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            employees = json.load(f)
        with open(SHIFTS_PATH, "r", encoding="utf-8") as f:
            shifts = json.load(f)
        if employees and shifts:
            def generate_simple_schedule(employees, shifts):
                planning = []
                unfilled = []
                for shift in shifts:
                    assigned = False
                    for emp in employees:
                        for av in emp.get('availability', []):
                            if av['day'] == shift['day'] and av['start'] <= shift['start'] and av['end'] >= shift['end']:
                                planning.append({
                                    'shift': shift,
                                    'employee': emp['name']
                                })
                                assigned = True
                                break
                        if assigned:
                            break
                    if not assigned:
                        unfilled.append(shift)
                diagnostic = None
                if unfilled:
                    diagnostic = f"Shifts non pourvus : {len(unfilled)}"
                return planning, diagnostic
            planning, diagnostic = generate_simple_schedule(employees, shifts)
            # Export Excel
            if st.button("Exporter le planning en Excel"):
                df = pd.DataFrame([
                    {
                        "Jour": p['shift']['day'],
                        "Début": p['shift']['start'],
                        "Fin": p['shift']['end'],
                        "Employé": p['employee']
                    } for p in planning
                ])
                filename = f"planning_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                excel_path = os.path.join(export_dir, filename)
                df.to_excel(excel_path, index=False)
                st.success(f"Planning exporté dans {excel_path}")
            # Export PDF
            if st.button("Exporter le planning en PDF"):
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                pdf.cell(200, 10, txt="Planning Hebdomadaire", ln=True, align='C')
                for p in planning:
                    txt = f"Jour: {p['shift']['day']} | Début: {p['shift']['start']} | Fin: {p['shift']['end']} | Employé: {p['employee']}"
                    pdf.cell(200, 10, txt=txt, ln=True)
                filename = f"planning_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                pdf_path = os.path.join(export_dir, filename)
                pdf.output(pdf_path)
                st.success(f"Planning exporté dans {pdf_path}")
    # Liste des fichiers exportés
    st.subheader("Plannings exportés")
    import glob
    files = glob.glob(os.path.join(export_dir, "planning_*.pdf")) + glob.glob(os.path.join(export_dir, "planning_*.xlsx"))
    if files:
        for f in files:
            col1, col2 = st.columns([3,1])
            with col1:
                st.write(os.path.basename(f))
            with col2:
                if st.button(f"Supprimer", key=f"del_{f}"):
                    os.remove(f)
                    st.success(f"Fichier supprimé : {os.path.basename(f)}")
                    st.rerun()
    else:
        st.info("Aucun planning exporté pour le moment.")

# --- Diagnostics ---
if page == "Diagnostics":
    st.subheader("Diagnostics et erreurs")
    st.info("Fonctionnalité à compléter : affichage des diagnostics en cas d'impossibilité de planning ou d'erreur.")
