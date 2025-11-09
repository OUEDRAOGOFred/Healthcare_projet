# 📱 KIT D'INTÉGRATION MOBILE - PRÉDICTION D'HOSPITALISATION

## 📦 Contenu du package

Ce dossier contient **tous les fichiers nécessaires** pour intégrer le modèle de prédiction d'hospitalisation dans votre application mobile.

---

## 📁 Fichiers fournis

### 🤖 **Modèle et Preprocessing**

| Fichier | Taille | Description | Obligatoire |
|---------|--------|-------------|-------------|
| `hospitalisation_model.tflite` | 10.86 KB | Modèle TensorFlow Lite optimisé | ✅ OUI |
| `hospitalisation_model.h5` | ~50 KB | Modèle Keras original (backup) | ❌ Non |
| `scaler.pkl` | ~2 KB | StandardScaler pour normalisation | ✅ OUI |
| `label_encoders.pkl` | ~5 KB | Encodeurs Python (pickle) | ⚠️ Optionnel* |
| `label_encoders.json` | ~8 KB | Encodeurs en JSON (mobile-friendly) | ✅ OUI |

*Pour mobile, utilisez le fichier **JSON** plutôt que le .pkl

### 📄 **Configuration et métadonnées**

| Fichier | Description |
|---------|-------------|
| `feature_names.json` | Liste des 16 features dans l'ordre exact |
| `model_metadata.json` | Métadonnées complètes du modèle |
| `mobile_implementation_guide.json` | Guide structuré JSON |

### 📚 **Documentation**

| Fichier | Description |
|---------|-------------|
| `GUIDE_INTEGRATION_MOBILE.md` | **Guide complet d'intégration** (LIRE EN PREMIER) |
| `exemple_integration_mobile.py` | Code Python d'exemple prêt à l'emploi |
| `hospitalisation_prediction.ipynb` | Notebook complet avec toute l'analyse |
| `README_INTEGRATION.md` | Ce fichier |

### 🛠️ **Scripts utilitaires**

| Fichier | Description |
|---------|-------------|
| `convert_pkl_to_json.py` | Script pour convertir .pkl → .json |
| `best_xgboost_model.pkl` | Modèle XGBoost (si besoin d'alternative) |

---

## 🚀 Démarrage rapide

### 1️⃣ **Lire la documentation**

```bash
# Ouvrir le guide principal
GUIDE_INTEGRATION_MOBILE.md
```

Ce guide contient :
- ✅ Architecture complète du système
- ✅ Exemples de code (Python, Kotlin, Swift)
- ✅ Instructions étape par étape
- ✅ FAQ et résolution de problèmes

### 2️⃣ **Fichiers minimum requis**

Pour intégrer dans votre app mobile, vous avez besoin de :

```
📦 Fichiers essentiels
├── hospitalisation_model.tflite   ← Modèle
├── scaler.pkl ou scaler.json      ← Normalisation
└── label_encoders.json            ← Encodages
```

### 3️⃣ **Tester localement**

```bash
# Installer les dépendances
pip install tensorflow numpy scikit-learn

# Tester l'exemple
python exemple_integration_mobile.py
```

Vous devriez voir :
```
✅ Prédicteur initialisé avec succès!
🎯 Risque d'hospitalisation: XX.X%
📊 Niveau de risque: FAIBLE/MODÉRÉ/ÉLEVÉ
```

---

## 📊 Vue d'ensemble du modèle

### Performances

| Métrique | Valeur | Importance |
|----------|--------|------------|
| **Recall** | 77.38% | ⭐⭐⭐ Crucial en médecine |
| Accuracy | 70.77% | ⭐⭐ Bonne performance globale |
| AUC-ROC | 79.29% | ⭐⭐⭐ Excellente discrimination |
| Precision | 9.70% | ⚠️ Faible (mais normal pour classes déséquilibrées) |

> **💡 Point clé** : Le modèle privilégie le **Recall** (77%) pour ne pas manquer de cas nécessitant une hospitalisation - essentiel en contexte médical !

### Données d'entrée

**10 champs à collecter de l'utilisateur :**
1. DEPARTEMENT (Pédiatrie, Traumatologie, Médecine, etc.)
2. CATEGORIE (Urgence, Consultation)
3. GENRE (M, F)
4. ASSURANCE (CNSS, Privée, Mutuelle, Aucune)
5. CAUSE CONSULTATION (Traumatisme, Maladie, Fièvre, etc.)
6. MECANISME (Accident, Chute, Naturel, etc.)
7. ORIGINE (Domicile, Transfert, Ambulance, etc.)
8. LIEU (Maison, Travail, Route, etc.)
9. AGE (année) - Numérique 0-120
10. AGE (mois) - Numérique 0-11

**6 champs calculés automatiquement :**
- MOIS (depuis date système)
- JOUR_SEMAINE (depuis date système)
- HEURE (depuis heure système)
- EST_WEEKEND (calculé depuis JOUR_SEMAINE)
- GROUPE_AGE (calculé depuis AGE)
- RISQUE_AGE (calculé depuis AGE)

### Sortie

- **Probabilité** : Valeur entre 0.0 et 1.0
- **Interprétation** :
  - `< 0.3` → 🟢 Risque **FAIBLE**
  - `0.3 - 0.7` → 🟠 Risque **MODÉRÉ**
  - `> 0.7` → 🔴 Risque **ÉLEVÉ**

---

## 💻 Exemple de code minimal

```python
import tensorflow as tf
import json
import pickle
import numpy as np

# 1. Charger le modèle
interpreter = tf.lite.Interpreter(model_path="hospitalisation_model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# 2. Charger les encodeurs et le scaler
with open('label_encoders.json', 'r') as f:
    encoders = json.load(f)
with open('scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

# 3. Données patient (exemple)
patient = {
    'DEPARTEMENT': 'Pédiatrie',
    'CATEGORIE': 'Urgence',
    # ... (voir guide pour la liste complète)
}

# 4. Encoder et normaliser (voir guide pour le code complet)
# ...

# 5. Prédire
interpreter.set_tensor(input_details[0]['index'], input_data)
interpreter.invoke()
output = interpreter.get_tensor(output_details[0]['index'])
probability = float(output[0][0])

print(f"Probabilité d'hospitalisation: {probability*100:.1f}%")
```

> **📖 Code complet** : Voir `exemple_integration_mobile.py`

---

## 🎯 Workflow d'intégration

```
┌─────────────────────────────────────────────────────────────┐
│ 1. LIRE LE GUIDE                                            │
│    → GUIDE_INTEGRATION_MOBILE.md                            │
├─────────────────────────────────────────────────────────────┤
│ 2. COMPRENDRE L'ARCHITECTURE                                │
│    → Voir schéma dans le guide                              │
├─────────────────────────────────────────────────────────────┤
│ 3. CONFIGURER VOTRE ENVIRONNEMENT                           │
│    → Installer TensorFlow Lite                              │
│    → Copier les fichiers .tflite, .json, .pkl               │
├─────────────────────────────────────────────────────────────┤
│ 4. CRÉER L'INTERFACE UTILISATEUR                            │
│    → Formulaire avec 10 champs                              │
│    → Affichage du résultat (couleur + recommandation)       │
├─────────────────────────────────────────────────────────────┤
│ 5. IMPLÉMENTER LA LOGIQUE                                   │
│    → Calcul features auto                                   │
│    → Encodage catégoriques                                  │
│    → Normalisation                                          │
│    → Prédiction TFLite                                      │
├─────────────────────────────────────────────────────────────┤
│ 6. TESTER                                                   │
│    → Utiliser exemple_integration_mobile.py                 │
│    → Valider avec différents cas                            │
├─────────────────────────────────────────────────────────────┤
│ 7. DÉPLOYER                                                 │
│    → Packager dans l'app mobile                             │
│    → Tester hors ligne                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Technologies supportées

### ✅ Plateformes mobiles

| Plateforme | Bibliothèque | Documentation |
|------------|--------------|---------------|
| **Android** | TensorFlow Lite (Java/Kotlin) | [Guide Android](https://www.tensorflow.org/lite/android) |
| **iOS** | TensorFlow Lite (Swift) | [Guide iOS](https://www.tensorflow.org/lite/ios) |
| **Flutter** | tflite_flutter | [Package](https://pub.dev/packages/tflite_flutter) |
| **React Native** | react-native-tensorflow-lite | [GitHub](https://github.com/shaqian/react-native-tensorflow-lite) |

### 📱 Formats supportés

- ✅ **TensorFlow Lite** (.tflite) - Recommandé pour mobile
- ✅ **Keras** (.h5) - Pour backend serveur
- ✅ **Pickle** (.pkl) - Pour Python
- ✅ **JSON** - Pour mobile/web

---

## ❓ FAQ

### Q: Puis-je utiliser le modèle sans connexion internet ?
**R:** ✅ **OUI !** Le modèle TFLite fonctionne 100% hors ligne.

### Q: Quelle est la taille totale des fichiers à embarquer ?
**R:** Environ **25 KB** (très léger) :
- Model .tflite : 10.86 KB
- Encodeurs JSON : 8 KB
- Scaler : 2 KB
- Métadonnées : 4 KB

### Q: Comment gérer les mises à jour du modèle ?
**R:** Deux options :
1. **Mise à jour de l'app** : Remplacer les fichiers et publier une nouvelle version
2. **Téléchargement dynamique** : Télécharger les nouveaux fichiers depuis un serveur

### Q: Le modèle est-il certifié pour usage médical ?
**R:** ⚠️ **NON**. C'est un **outil d'aide à la décision** uniquement. Les décisions médicales doivent être prises par des professionnels qualifiés.

### Q: Que faire si une valeur catégorique n'existe pas dans les encodeurs ?
**R:** Options :
1. Utiliser "Autre" si disponible
2. Afficher une erreur à l'utilisateur
3. Utiliser la valeur la plus proche sémantiquement

### Q: Comment convertir scaler.pkl en JSON pour mobile ?
**R:** Exécutez `convert_pkl_to_json.py` ou voir le notebook section finale.

---

## 📞 Support

### 📧 Contact
- Email technique : [votre-email@domain.com]
- Slack : [#hackathon-ml-support]

### 📚 Ressources
- **Guide principal** : `GUIDE_INTEGRATION_MOBILE.md`
- **Notebook complet** : `hospitalisation_prediction.ipynb`
- **Exemple de code** : `exemple_integration_mobile.py`
- **Métadonnées** : `model_metadata.json`

### 🐛 Problèmes connus
1. **Fichiers .pkl sur mobile** → Utiliser JSON à la place
2. **Ordre des features** → Respecter l'ordre EXACT (voir guide)
3. **Normalisation** → Toujours appliquer le scaler

---

## ✅ Checklist avant déploiement

Avant de déployer votre application, vérifiez :

- [ ] ✅ Modèle TFLite chargé et testé
- [ ] ✅ Les 10 champs utilisateur sont collectés
- [ ] ✅ Les 6 features auto sont calculées correctement
- [ ] ✅ Encodage des catégories fonctionne (test avec `label_encoders.json`)
- [ ] ✅ Normalisation appliquée avec le scaler
- [ ] ✅ Prédiction retourne une probabilité entre 0 et 1
- [ ] ✅ Interprétation du risque (Faible/Modéré/Élevé) est claire
- [ ] ✅ Interface utilisateur intuitive et colorée
- [ ] ✅ Gestion des erreurs (champs manquants, valeurs invalides)
- [ ] ✅ Tests unitaires passent
- [ ] ✅ Testé avec différents scénarios patients
- [ ] ✅ Performance acceptable (< 100ms par prédiction)
- [ ] ✅ Fonctionne 100% hors ligne
- [ ] ✅ Disclaimer médical affiché ("outil d'aide à la décision")

---

## 🏆 Informations sur le modèle

### Entraînement
- **Dataset** : 32,024 admissions aux urgences
- **Features** : 16 (9 catégoriques + 7 numériques)
- **Classe cible** : Hospitalisation (Oui/Non)
- **Déséquilibre** : 96% non hospitalisés, 4% hospitalisés
- **Validation** : 10-fold Stratified Cross-Validation
- **Optimisation** : GridSearchCV

### Architecture
- **Type** : Neural Network (Deep Learning)
- **Couches** : 
  - Dense(128, relu) + BatchNorm + Dropout(0.4)
  - Dense(64, relu) + BatchNorm + Dropout(0.3)
  - Dense(32, relu) + Dropout(0.2)
  - Dense(16, relu) + Dropout(0.1)
  - Dense(1, sigmoid)
- **Optimiseur** : Adam
- **Loss** : Binary Crossentropy
- **Callbacks** : EarlyStopping, ReduceLROnPlateau

### Optimisations TFLite
- ✅ Float16 quantization
- ✅ Taille réduite : 10.86 KB
- ✅ Inférence rapide : < 10ms
- ✅ Compatible mobile

---

## 📅 Historique des versions

| Version | Date | Description |
|---------|------|-------------|
| 1.0 | 08/11/2025 | Version initiale pour hackathon |

---

## 📜 Licence

Ce modèle est fourni **à titre d'exemple** dans le cadre d'un hackathon.  
**Usage médical** : Outil d'aide à la décision uniquement, pas un dispositif médical certifié.

---

## 🎉 Bon courage pour le hackathon !

N'hésitez pas à consulter le guide complet (`GUIDE_INTEGRATION_MOBILE.md`) et l'exemple de code (`exemple_integration_mobile.py`) pour plus de détails.

**Bonne intégration !** 🚀💪
