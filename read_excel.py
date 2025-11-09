import pandas as pd

# Lire le fichier Excel
file_path = r'c:\Users\hp\Downloads\Startup_code\Admission _Urgences.xlsx'

# Lire toutes les feuilles
excel_file = pd.ExcelFile(file_path)

print("=== Feuilles disponibles dans le fichier ===")
print(excel_file.sheet_names)
print()

# Lire la première feuille
df = pd.read_excel(file_path, sheet_name=0)

print("=== Aperçu des données (premières lignes) ===")
print(df.head(10))
print()

print("=== Informations sur les colonnes ===")
print(df.info())
print()

print("=== Statistiques descriptives ===")
print(df.describe())
print()

print(f"Nombre total de lignes: {len(df)}")
print(f"Nombre de colonnes: {len(df.columns)}")
