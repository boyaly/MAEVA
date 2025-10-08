# MAEVA Restaurant Scheduler

Application Streamlit pour la gestion des employés et la planification optimale d'un restaurant.

## Fonctionnalités
- Ajout, modification, suppression d'employés
- Gestion des disponibilités, métiers, congés et vacances
- Génération de planning optimal
- Export PDF et Excel
- Diagnostics en cas d'impossibilité de planning

## Technologies
- Python 3.10
- Streamlit
- pandas
- fpdf
- openpyxl

## Structure
- `data/` : fichiers JSON (employés, shifts)
- `scheduler/` : logique métier et interface

## Lancement
```bash
streamlit run scheduler/employee_form.py
```
