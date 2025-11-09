import pickle
import json
from sklearn.preprocessing import LabelEncoder

# Charger les encodeurs
with open('label_encoders.pkl', 'rb') as f:
    encoders = pickle.load(f)

# Convertir en JSON
json_encoders = {}
for key, encoder in encoders.items():
    # Créer un mapping texte -> nombre
    json_encoders[key] = {
        str(cls): int(idx) 
        for idx, cls in enumerate(encoder.classes_)
    }

# Sauvegarder en JSON
with open('label_encoders.json', 'w', encoding='utf-8') as f:
    json.dump(json_encoders, f, indent=2, ensure_ascii=False)

print("✅ Fichier label_encoders.json créé avec succès!")

# Afficher un aperçu
print("\n📋 Aperçu des encodages:")
for feature, mappings in list(json_encoders.items())[:3]:
    print(f"\n{feature}:")
    for value, code in mappings.items():
        print(f"  '{value}' → {code}")
