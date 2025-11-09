# 📱 GUIDE D'INTÉGRATION MOBILE - PRÉDICTION D'HOSPITALISATION

## 📋 Table des matières
1. [Vue d'ensemble](#vue-densemble)
2. [Fichiers fournis](#fichiers-fournis)
3. [Architecture du système](#architecture-du-système)
4. [Implémentation étape par étape](#implémentation-étape-par-étape)
5. [Exemples de code](#exemples-de-code)
6. [Tests et validation](#tests-et-validation)
7. [FAQ et dépannage](#faq-et-dépannage)

---

## 🎯 Vue d'ensemble

### Objectif
Intégrer un modèle de Machine Learning (TensorFlow Lite) dans une application mobile pour **prédire le risque d'hospitalisation** d'un patient aux urgences.

### Caractéristiques du modèle
- **Format** : TensorFlow Lite (.tflite)
- **Taille** : 10.86 KB (très léger !)
- **Entrées** : 16 features (caractéristiques du patient)
- **Sortie** : Probabilité d'hospitalisation (0.0 à 1.0)
- **Performance** : 
  - Accuracy : 70.77%
  - **Recall : 77.38%** (crucial en médecine - détecte 77% des cas nécessitant hospitalisation)
  - AUC-ROC : 79.29%

### Avantages
✅ Fonctionne **hors ligne** (pas besoin d'internet)  
✅ **Rapide** (inférence en millisecondes)  
✅ **Léger** (< 11 KB)  
✅ Compatible Android & iOS

---

## 📁 Fichiers fournis

Tous ces fichiers se trouvent dans le dossier `Startup_code/` :

```
📦 Fichiers pour l'application mobile
├── 📄 hospitalisation_model.tflite      ← Modèle principal (10.86 KB)
├── 📄 scaler.pkl                        ← Pour normaliser les données
├── 📄 label_encoders.pkl                ← Pour encoder les catégories
├── 📄 feature_names.json                ← Liste des 16 features
├── 📄 model_metadata.json               ← Métadonnées du modèle
└── 📄 mobile_implementation_guide.json  ← Guide structuré (JSON)
```

### Description des fichiers

| Fichier | Utilité | Obligatoire |
|---------|---------|-------------|
| `hospitalisation_model.tflite` | Modèle de prédiction | ✅ OUI |
| `scaler.pkl` | Normalisation des valeurs numériques | ✅ OUI |
| `label_encoders.pkl` | Conversion texte → nombres pour catégories | ✅ OUI |
| `feature_names.json` | Liste et ordre des features | ✅ OUI |
| `model_metadata.json` | Informations sur le modèle | ⚠️ Recommandé |
| `mobile_implementation_guide.json` | Guide technique | ℹ️ Optionnel |

---

## 🏗️ Architecture du système

```
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION MOBILE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1️⃣ INTERFACE UTILISATEUR                                   │
│     ┌────────────────────────────────────────┐              │
│     │ Formulaire : 10 champs à remplir       │              │
│     │ - DEPARTEMENT                          │              │
│     │ - CATEGORIE                            │              │
│     │ - GENRE                                │              │
│     │ - ASSURANCE                            │              │
│     │ - CAUSE CONSULTATION                   │              │
│     │ - MECANISME                            │              │
│     │ - ORIGINE                              │              │
│     │ - LIEU                                 │              │
│     │ - AGE (année)                          │              │
│     │ - AGE (mois)                           │              │
│     └────────────────────────────────────────┘              │
│                      ⬇️                                      │
│  2️⃣ CALCUL AUTOMATIQUE (6 features)                         │
│     ┌────────────────────────────────────────┐              │
│     │ Date/Heure système → MOIS, JOUR_SEMAINE│              │
│     │                     HEURE, EST_WEEKEND │              │
│     │ AGE → GROUPE_AGE, RISQUE_AGE           │              │
│     └────────────────────────────────────────┘              │
│                      ⬇️                                      │
│  3️⃣ PREPROCESSING                                           │
│     ┌────────────────────────────────────────┐              │
│     │ label_encoders.pkl                     │              │
│     │ → Encode 9 features catégoriques       │              │
│     │                                         │              │
│     │ scaler.pkl                             │              │
│     │ → Normalise les 16 features            │              │
│     └────────────────────────────────────────┘              │
│                      ⬇️                                      │
│  4️⃣ PRÉDICTION                                              │
│     ┌────────────────────────────────────────┐              │
│     │ hospitalisation_model.tflite           │              │
│     │ → Input: array[16] float32             │              │
│     │ → Output: probabilité (0.0 - 1.0)      │              │
│     └────────────────────────────────────────┘              │
│                      ⬇️                                      │
│  5️⃣ AFFICHAGE DU RÉSULTAT                                   │
│     ┌────────────────────────────────────────┐              │
│     │ < 30% → 🟢 Risque FAIBLE               │              │
│     │ 30-70% → 🟠 Risque MODÉRÉ              │              │
│     │ > 70% → 🔴 Risque ÉLEVÉ                │              │
│     └────────────────────────────────────────┘              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Implémentation étape par étape

### ÉTAPE 1 : Configuration initiale

#### Pour Android (Kotlin/Java)

```gradle
// build.gradle (app)
dependencies {
    // TensorFlow Lite
    implementation 'org.tensorflow:tensorflow-lite:2.13.0'
    implementation 'org.tensorflow:tensorflow-lite-support:0.4.4'
    
    // Pour charger les fichiers .pkl (optionnel, peut être remplacé par JSON)
    // Vous devrez convertir .pkl en JSON ou créer une version compatible
}
```

#### Pour iOS (Swift)

```swift
// Podfile
pod 'TensorFlowLiteSwift', '~> 2.13.0'
```

#### Pour Flutter

```yaml
# pubspec.yaml
dependencies:
  tflite_flutter: ^0.10.0
```

---

### ÉTAPE 2 : Structure des données

#### Les 16 features (dans cet ordre EXACT) :

```javascript
// 9 FEATURES CATÉGORIQUES (à encoder)
const categoricalFeatures = [
  'DEPARTEMENT',           // Index 0
  'CATEGORIE',             // Index 1
  'GENRE',                 // Index 2
  'ASSURANCE',             // Index 3
  'CAUSE CONSULTATION',    // Index 4
  'MECANISME',             // Index 5
  'ORIGINE',               // Index 6
  'LIEU',                  // Index 7
  'GROUPE_AGE'             // Index 8
];

// 7 FEATURES NUMÉRIQUES
const numericFeatures = [
  'AGE (année)',           // Index 9
  'AGE (mois)',            // Index 10
  'MOIS',                  // Index 11
  'JOUR_SEMAINE',          // Index 12
  'HEURE',                 // Index 13
  'EST_WEEKEND',           // Index 14
  'RISQUE_AGE'             // Index 15
];
```

#### Dictionnaire des encodages (label_encoders.pkl)

**⚠️ IMPORTANT** : Vous devez utiliser exactement ces mappings pour encoder les valeurs :

```json
{
  "DEPARTEMENT": {
    "Autre": 0,
    "Chirurgie": 1,
    "Médecine": 2,
    "Pédiatrie": 3,
    "Traumatologie": 4
  },
  "CATEGORIE": {
    "Consultation": 0,
    "Urgence": 1
  },
  "GENRE": {
    "F": 0,
    "M": 1
  },
  "ASSURANCE": {
    "Aucune": 0,
    "CNSS": 1,
    "Mutuelle": 2,
    "Privée": 3
  },
  "GROUPE_AGE": {
    "Ado": 0,
    "Adulte": 1,
    "Enfant": 2,
    "Nourrisson": 3,
    "Pré-ado": 4
  }
  // ... (voir le fichier complet dans label_encoders.pkl converti en JSON)
}
```

---

### ÉTAPE 3 : Collecte des données utilisateur

#### Interface utilisateur recommandée

```
┌──────────────────────────────────────────┐
│  🏥 ÉVALUATION DU RISQUE D'HOSPITALISATION│
├──────────────────────────────────────────┤
│                                           │
│ 📋 Informations du patient                │
│                                           │
│ Département:                              │
│ ┌─────────────────────────────────────┐  │
│ │ Pédiatrie                       ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Catégorie:                                │
│ ┌─────────────────────────────────────┐  │
│ │ Urgence                         ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Genre:                                    │
│ ( ) Masculin  ( ) Féminin                 │
│                                           │
│ Assurance:                                │
│ ┌─────────────────────────────────────┐  │
│ │ CNSS                            ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Cause de consultation:                    │
│ ┌─────────────────────────────────────┐  │
│ │ Fièvre                          ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Mécanisme:                                │
│ ┌─────────────────────────────────────┐  │
│ │ Naturel                         ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Origine:                                  │
│ ┌─────────────────────────────────────┐  │
│ │ Domicile                        ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Lieu:                                     │
│ ┌─────────────────────────────────────┐  │
│ │ Maison                          ▼   │  │
│ └─────────────────────────────────────┘  │
│                                           │
│ Âge:                                      │
│ ┌──────────┐  ┌──────────┐               │
│ │    5     │  │    3     │               │
│ └──────────┘  └──────────┘               │
│   années         mois                     │
│                                           │
│  ┌─────────────────────────────────────┐ │
│  │    🔍 ÉVALUER LE RISQUE             │ │
│  └─────────────────────────────────────┘ │
│                                           │
└──────────────────────────────────────────┘
```

#### Valeurs possibles pour chaque champ

**DEPARTEMENT** : 
- Pédiatrie
- Traumatologie
- Médecine
- Chirurgie
- Autre

**CATEGORIE** :
- Urgence
- Consultation

**GENRE** :
- M (Masculin)
- F (Féminin)

**ASSURANCE** :
- CNSS
- Privée
- Mutuelle
- Aucune

**CAUSE CONSULTATION** :
- Traumatisme
- Maladie
- Fièvre
- Douleur
- Accident
- Autre

**MECANISME** :
- Accident
- Chute
- Naturel
- Agression
- Autre

**ORIGINE** :
- Domicile
- Transfert
- Ambulance
- Police
- Autre

**LIEU** :
- Maison
- Travail
- Route
- École
- Autre

**AGE (année)** : 0 - 100

**AGE (mois)** : 0 - 11

---

### ÉTAPE 4 : Calcul automatique des features

```python
from datetime import datetime

def calculate_automatic_features(age_annee):
    """
    Calcule automatiquement les 6 features dérivées
    """
    now = datetime.now()
    
    # Features temporelles
    MOIS = now.month                    # 1-12
    JOUR_SEMAINE = now.weekday()        # 0-6 (0=Lundi, 6=Dimanche)
    HEURE = now.hour                    # 0-23
    EST_WEEKEND = 1 if JOUR_SEMAINE >= 5 else 0
    
    # Groupe d'âge
    if age_annee <= 1:
        GROUPE_AGE = "Nourrisson"
    elif age_annee <= 5:
        GROUPE_AGE = "Enfant"
    elif age_annee <= 12:
        GROUPE_AGE = "Pré-ado"
    elif age_annee <= 18:
        GROUPE_AGE = "Ado"
    else:
        GROUPE_AGE = "Adulte"
    
    # Risque lié à l'âge
    RISQUE_AGE = 1 if (age_annee <= 1 or age_annee >= 18) else 0
    
    return {
        'MOIS': MOIS,
        'JOUR_SEMAINE': JOUR_SEMAINE,
        'HEURE': HEURE,
        'EST_WEEKEND': EST_WEEKEND,
        'GROUPE_AGE': GROUPE_AGE,
        'RISQUE_AGE': RISQUE_AGE
    }
```

---

### ÉTAPE 5 : Encodage des données

```python
import json
import pickle
import numpy as np

# Charger les encodeurs
with open('label_encoders.pkl', 'rb') as f:
    label_encoders = pickle.load(f)

# Charger le scaler
with open('scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

def preprocess_data(user_data):
    """
    Prétraite les données utilisateur pour le modèle
    
    Args:
        user_data (dict): Dictionnaire avec les 16 features
        
    Returns:
        numpy.array: Tableau normalisé prêt pour le modèle (shape: [1, 16])
    """
    
    # 1. Encoder les features catégoriques (dans l'ordre)
    categorical_features = [
        'DEPARTEMENT',
        'CATEGORIE',
        'GENRE',
        'ASSURANCE',
        'CAUSE CONSULTATION',
        'MECANISME',
        'ORIGINE',
        'LIEU',
        'GROUPE_AGE'
    ]
    
    encoded_categorical = []
    for feature_name in categorical_features:
        value = user_data[feature_name]
        # Encoder la valeur
        encoded = label_encoders[feature_name].transform([value])[0]
        encoded_categorical.append(encoded)
    
    # 2. Récupérer les features numériques (dans l'ordre)
    numeric_features = [
        user_data['AGE (année)'],
        user_data['AGE (mois)'],
        user_data['MOIS'],
        user_data['JOUR_SEMAINE'],
        user_data['HEURE'],
        user_data['EST_WEEKEND'],
        user_data['RISQUE_AGE']
    ]
    
    # 3. Combiner : [catégoriques encodées] + [numériques]
    input_array = encoded_categorical + numeric_features
    
    # 4. Convertir en numpy array
    input_array = np.array([input_array], dtype=np.float32)
    
    # 5. Normaliser avec le scaler
    input_scaled = scaler.transform(input_array)
    
    return input_scaled.astype(np.float32)
```

---

### ÉTAPE 6 : Prédiction avec TensorFlow Lite

```python
import tensorflow as tf

# Charger le modèle TFLite
interpreter = tf.lite.Interpreter(model_path="hospitalisation_model.tflite")
interpreter.allocate_tensors()

# Obtenir les détails input/output
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

def predict_hospitalisation(preprocessed_data):
    """
    Fait une prédiction d'hospitalisation
    
    Args:
        preprocessed_data (numpy.array): Données prétraitées (shape: [1, 16])
        
    Returns:
        float: Probabilité d'hospitalisation (0.0 - 1.0)
    """
    
    # Définir l'input
    interpreter.set_tensor(input_details[0]['index'], preprocessed_data)
    
    # Exécuter l'inférence
    interpreter.invoke()
    
    # Récupérer le résultat
    output_data = interpreter.get_tensor(output_details[0]['index'])
    probability = float(output_data[0][0])
    
    return probability
```

---

### ÉTAPE 7 : Interprétation et affichage

```python
def interpret_risk(probability):
    """
    Interprète la probabilité d'hospitalisation
    
    Args:
        probability (float): Probabilité entre 0.0 et 1.0
        
    Returns:
        dict: Niveau de risque et recommandations
    """
    
    if probability < 0.3:
        return {
            'level': 'FAIBLE',
            'color': '#4CAF50',  # Vert
            'icon': '✅',
            'message': 'Risque faible d\'hospitalisation',
            'recommendation': 'Surveillance standard. Traitement ambulatoire possible.',
            'percentage': f'{probability*100:.1f}%'
        }
    elif probability < 0.7:
        return {
            'level': 'MODÉRÉ',
            'color': '#FF9800',  # Orange
            'icon': '⚠️',
            'message': 'Risque modéré d\'hospitalisation',
            'recommendation': 'Surveillance accrue recommandée. Préparer une éventuelle admission.',
            'percentage': f'{probability*100:.1f}%'
        }
    else:
        return {
            'level': 'ÉLEVÉ',
            'color': '#F44336',  # Rouge
            'icon': '🚨',
            'message': 'Risque élevé d\'hospitalisation',
            'recommendation': 'Hospitalisation probable. Préparer immédiatement : chambre, dossier médical, équipe.',
            'percentage': f'{probability*100:.1f}%'
        }
```

#### Exemple d'affichage du résultat

```
┌──────────────────────────────────────────┐
│      🚨 RISQUE ÉLEVÉ DÉTECTÉ             │
├──────────────────────────────────────────┤
│                                           │
│  Probabilité d'hospitalisation:           │
│                                           │
│         ██████████████░░░░░  73.8%        │
│                                           │
│  📊 Analyse:                              │
│  • Risque: ÉLEVÉ                          │
│  • Confiance du modèle: 79%               │
│                                           │
│  💡 Recommandation:                       │
│  Hospitalisation probable.                │
│  Actions immédiates:                      │
│  → Préparer une chambre                   │
│  → Alerter le médecin de garde            │
│  → Rassembler le dossier médical          │
│  → Informer la famille                    │
│                                           │
│  ⏰ Évaluation effectuée:                 │
│  08/11/2025 à 14:32                       │
│                                           │
│  ┌────────────┐  ┌────────────┐          │
│  │   DÉTAILS  │  │  HISTORIQUE│          │
│  └────────────┘  └────────────┘          │
│                                           │
│           [  FERMER  ]                    │
│                                           │
└──────────────────────────────────────────┘
```

---

## 💻 Exemples de code complets

### Exemple Python complet

```python
"""
Exemple complet de prédiction d'hospitalisation
"""
import numpy as np
import pickle
import tensorflow as tf
from datetime import datetime

class HospitalisationPredictor:
    def __init__(self, model_path, scaler_path, encoders_path):
        """Initialise le prédicteur"""
        # Charger le modèle TFLite
        self.interpreter = tf.lite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        
        # Charger le scaler
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
        
        # Charger les encodeurs
        with open(encoders_path, 'rb') as f:
            self.label_encoders = pickle.load(f)
    
    def calculate_auto_features(self, age_annee):
        """Calcule les features automatiques"""
        now = datetime.now()
        
        # Groupe d'âge
        if age_annee <= 1:
            groupe_age = "Nourrisson"
        elif age_annee <= 5:
            groupe_age = "Enfant"
        elif age_annee <= 12:
            groupe_age = "Pré-ado"
        elif age_annee <= 18:
            groupe_age = "Ado"
        else:
            groupe_age = "Adulte"
        
        return {
            'MOIS': now.month,
            'JOUR_SEMAINE': now.weekday(),
            'HEURE': now.hour,
            'EST_WEEKEND': 1 if now.weekday() >= 5 else 0,
            'GROUPE_AGE': groupe_age,
            'RISQUE_AGE': 1 if (age_annee <= 1 or age_annee >= 18) else 0
        }
    
    def preprocess(self, patient_data):
        """Prétraite les données patient"""
        # Ordre des features catégoriques
        cat_features = [
            'DEPARTEMENT', 'CATEGORIE', 'GENRE', 'ASSURANCE',
            'CAUSE CONSULTATION', 'MECANISME', 'ORIGINE', 'LIEU', 'GROUPE_AGE'
        ]
        
        # Encoder les catégories
        encoded = []
        for feat in cat_features:
            value = patient_data[feat]
            enc_value = self.label_encoders[feat].transform([value])[0]
            encoded.append(enc_value)
        
        # Ajouter les features numériques
        numeric = [
            patient_data['AGE (année)'],
            patient_data['AGE (mois)'],
            patient_data['MOIS'],
            patient_data['JOUR_SEMAINE'],
            patient_data['HEURE'],
            patient_data['EST_WEEKEND'],
            patient_data['RISQUE_AGE']
        ]
        
        # Combiner
        input_array = np.array([encoded + numeric], dtype=np.float32)
        
        # Normaliser
        input_scaled = self.scaler.transform(input_array)
        
        return input_scaled.astype(np.float32)
    
    def predict(self, patient_data):
        """Fait une prédiction"""
        # Ajouter les features auto
        auto_features = self.calculate_auto_features(patient_data['AGE (année)'])
        patient_data.update(auto_features)
        
        # Prétraiter
        preprocessed = self.preprocess(patient_data)
        
        # Prédire
        self.interpreter.set_tensor(self.input_details[0]['index'], preprocessed)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]['index'])
        
        probability = float(output[0][0])
        
        # Interpréter
        if probability < 0.3:
            risk_level = "FAIBLE"
        elif probability < 0.7:
            risk_level = "MODÉRÉ"
        else:
            risk_level = "ÉLEVÉ"
        
        return {
            'probability': probability,
            'percentage': f'{probability*100:.1f}%',
            'risk_level': risk_level
        }

# UTILISATION
if __name__ == "__main__":
    # Initialiser le prédicteur
    predictor = HospitalisationPredictor(
        model_path="hospitalisation_model.tflite",
        scaler_path="scaler.pkl",
        encoders_path="label_encoders.pkl"
    )
    
    # Données du patient
    patient = {
        'DEPARTEMENT': 'Pédiatrie',
        'CATEGORIE': 'Urgence',
        'GENRE': 'M',
        'ASSURANCE': 'CNSS',
        'CAUSE CONSULTATION': 'Fièvre',
        'MECANISME': 'Naturel',
        'ORIGINE': 'Domicile',
        'LIEU': 'Maison',
        'AGE (année)': 5,
        'AGE (mois)': 3
    }
    
    # Prédire
    result = predictor.predict(patient)
    
    print(f"🎯 Risque d'hospitalisation: {result['percentage']}")
    print(f"📊 Niveau de risque: {result['risk_level']}")
```

### Exemple Android (Kotlin)

```kotlin
import org.tensorflow.lite.Interpreter
import java.io.FileInputStream
import java.nio.MappedByteBuffer
import java.nio.channels.FileChannel
import java.util.*

class HospitalisationPredictor(
    private val context: Context,
    private val modelPath: String = "hospitalisation_model.tflite"
) {
    private var interpreter: Interpreter? = null
    
    init {
        // Charger le modèle
        val model = loadModelFile()
        interpreter = Interpreter(model)
    }
    
    private fun loadModelFile(): MappedByteBuffer {
        val fileDescriptor = context.assets.openFd(modelPath)
        val inputStream = FileInputStream(fileDescriptor.fileDescriptor)
        val fileChannel = inputStream.channel
        val startOffset = fileDescriptor.startOffset
        val declaredLength = fileDescriptor.declaredLength
        return fileChannel.map(FileChannel.MapMode.READ_ONLY, startOffset, declaredLength)
    }
    
    fun predict(patientData: PatientData): PredictionResult {
        // Calculer les features auto
        val calendar = Calendar.getInstance()
        val mois = calendar.get(Calendar.MONTH) + 1
        val jourSemaine = calendar.get(Calendar.DAY_OF_WEEK) - 1
        val heure = calendar.get(Calendar.HOUR_OF_DAY)
        val estWeekend = if (jourSemaine >= 5) 1f else 0f
        
        // Calculer GROUPE_AGE
        val groupeAge = when {
            patientData.ageAnnee <= 1 -> "Nourrisson"
            patientData.ageAnnee <= 5 -> "Enfant"
            patientData.ageAnnee <= 12 -> "Pré-ado"
            patientData.ageAnnee <= 18 -> "Ado"
            else -> "Adulte"
        }
        
        val risqueAge = if (patientData.ageAnnee <= 1 || patientData.ageAnnee >= 18) 1f else 0f
        
        // Encoder les features catégoriques (utiliser vos mappings)
        val encodedDepartement = encodeDepartement(patientData.departement)
        val encodedCategorie = encodeCategorie(patientData.categorie)
        val encodedGenre = encodeGenre(patientData.genre)
        // ... encoder les autres
        
        // Créer l'input array [1, 16]
        val inputArray = Array(1) { FloatArray(16) }
        inputArray[0][0] = encodedDepartement
        inputArray[0][1] = encodedCategorie
        inputArray[0][2] = encodedGenre
        // ... continuer pour les 16 features
        
        // Normaliser (appliquer le scaler - à implémenter)
        val normalizedInput = applyScaler(inputArray)
        
        // Prédire
        val output = Array(1) { FloatArray(1) }
        interpreter?.run(normalizedInput, output)
        
        val probability = output[0][0]
        
        return PredictionResult(
            probability = probability,
            riskLevel = when {
                probability < 0.3f -> RiskLevel.LOW
                probability < 0.7f -> RiskLevel.MEDIUM
                else -> RiskLevel.HIGH
            }
        )
    }
    
    fun close() {
        interpreter?.close()
    }
}

data class PatientData(
    val departement: String,
    val categorie: String,
    val genre: String,
    val assurance: String,
    val causeConsultation: String,
    val mecanisme: String,
    val origine: String,
    val lieu: String,
    val ageAnnee: Int,
    val ageMois: Int
)

data class PredictionResult(
    val probability: Float,
    val riskLevel: RiskLevel
)

enum class RiskLevel {
    LOW, MEDIUM, HIGH
}
```

---

## ✅ Tests et validation

### Tests unitaires recommandés

```python
def test_preprocessing():
    """Test du preprocessing"""
    patient = {
        'DEPARTEMENT': 'Pédiatrie',
        'CATEGORIE': 'Urgence',
        'GENRE': 'M',
        'ASSURANCE': 'CNSS',
        'CAUSE CONSULTATION': 'Fièvre',
        'MECANISME': 'Naturel',
        'ORIGINE': 'Domicile',
        'LIEU': 'Maison',
        'AGE (année)': 5,
        'AGE (mois)': 3,
        'MOIS': 11,
        'JOUR_SEMAINE': 4,
        'HEURE': 14,
        'EST_WEEKEND': 0,
        'GROUPE_AGE': 'Enfant',
        'RISQUE_AGE': 0
    }
    
    preprocessed = preprocess_data(patient)
    
    # Vérifier la forme
    assert preprocessed.shape == (1, 16), f"Shape incorrecte: {preprocessed.shape}"
    
    # Vérifier le type
    assert preprocessed.dtype == np.float32, f"Type incorrect: {preprocessed.dtype}"
    
    # Vérifier que les valeurs sont normalisées
    assert preprocessed.min() >= -5 and preprocessed.max() <= 5, "Valeurs non normalisées"
    
    print("✅ Test preprocessing: OK")

def test_prediction():
    """Test de prédiction"""
    predictor = HospitalisationPredictor(
        model_path="hospitalisation_model.tflite",
        scaler_path="scaler.pkl",
        encoders_path="label_encoders.pkl"
    )
    
    patient = {
        'DEPARTEMENT': 'Pédiatrie',
        'CATEGORIE': 'Urgence',
        'GENRE': 'M',
        'ASSURANCE': 'CNSS',
        'CAUSE CONSULTATION': 'Fièvre',
        'MECANISME': 'Naturel',
        'ORIGINE': 'Domicile',
        'LIEU': 'Maison',
        'AGE (année)': 5,
        'AGE (mois)': 3
    }
    
    result = predictor.predict(patient)
    
    # Vérifier que la probabilité est entre 0 et 1
    assert 0 <= result['probability'] <= 1, f"Probabilité invalide: {result['probability']}"
    
    # Vérifier le niveau de risque
    assert result['risk_level'] in ['FAIBLE', 'MODÉRÉ', 'ÉLEVÉ'], f"Niveau invalide: {result['risk_level']}"
    
    print(f"✅ Test prédiction: OK - Risque {result['risk_level']} ({result['percentage']})")

# Exécuter les tests
test_preprocessing()
test_prediction()
```

### Cas de test recommandés

| Scénario | AGE | CATEGORIE | Risque attendu |
|----------|-----|-----------|----------------|
| Nourrisson urgence | 0-1 ans | Urgence | ÉLEVÉ |
| Enfant consultation | 5 ans | Consultation | FAIBLE |
| Adulte urgence | 50 ans | Urgence | MODÉRÉ-ÉLEVÉ |
| Ado consultation | 15 ans | Consultation | FAIBLE |

---

## ❓ FAQ et dépannage

### Q1: Le modèle retourne toujours la même probabilité

**Réponse** : Vérifiez que :
1. Les features sont dans le **bon ordre** (9 catégoriques puis 7 numériques)
2. Les valeurs catégoriques sont **bien encodées** avec les bons mappings
3. Le **scaler** est appliqué correctement
4. Les données sont converties en **float32**

### Q2: Comment gérer les valeurs manquantes ?

**Réponse** : Le modèle nécessite **toutes les 16 features**. Options :
- Demander à l'utilisateur de remplir tous les champs (recommandé)
- Utiliser des valeurs par défaut (ex: "Autre", 0)
- Afficher un message d'erreur

### Q3: Le modèle peut-il fonctionner hors ligne ?

**Réponse** : **OUI !** TensorFlow Lite fonctionne 100% hors ligne. Incluez simplement les fichiers (.tflite, .pkl) dans votre application.

### Q4: Quelle est la taille totale des fichiers ?

**Réponse** :
- `hospitalisation_model.tflite` : 10.86 KB
- `scaler.pkl` : ~2 KB
- `label_encoders.pkl` : ~5 KB
- **TOTAL : ~18 KB** (très léger !)

### Q5: Comment mettre à jour le modèle ?

**Réponse** :
1. Remplacez les fichiers `.tflite`, `.pkl` dans l'app
2. Publiez une mise à jour
3. Ou téléchargez dynamiquement depuis un serveur

### Q6: Le modèle est-il précis ?

**Réponse** :
- **Recall : 77.38%** → Détecte 77% des cas nécessitant hospitalisation
- **AUC-ROC : 79.29%** → Bonne capacité de discrimination
- ⚠️ **Ce n'est qu'une aide à la décision**, pas un diagnostic

### Q7: Comment interpréter les seuils ?

**Réponse** :
- **< 30%** : Risque faible (soins ambulatoires)
- **30-70%** : Risque modéré (surveillance)
- **> 70%** : Risque élevé (hospitalisation probable)

Vous pouvez ajuster ces seuils selon vos besoins !

### Q8: Problème avec les fichiers .pkl sur mobile

**Réponse** : Les fichiers `.pkl` sont du Python. Options :
1. **Convertir en JSON** (recommandé pour mobile)
2. Utiliser une bibliothèque pickle pour votre langage
3. Coder les mappings directement dans le code

**Exemple de conversion .pkl → JSON :**

```python
import pickle
import json

# Charger le .pkl
with open('label_encoders.pkl', 'rb') as f:
    encoders = pickle.load(f)

# Convertir en dictionnaire JSON
json_encoders = {}
for key, encoder in encoders.items():
    json_encoders[key] = {
        cls: idx for idx, cls in enumerate(encoder.classes_)
    }

# Sauvegarder en JSON
with open('label_encoders.json', 'w') as f:
    json.dump(json_encoders, f, indent=2)
```

---

## 📞 Support et contact

Pour toute question technique :
- 📧 Email : [votre-email@domain.com]
- 💬 Slack/Teams : [votre-channel]
- 📱 WhatsApp : [votre-numéro]

**Fichiers de référence** :
- `hospitalisation_prediction.ipynb` : Notebook complet avec toute l'analyse
- `model_metadata.json` : Informations sur le modèle
- `mobile_implementation_guide.json` : Guide structuré JSON

---

## 🎯 Checklist d'intégration

Avant de déployer, vérifiez :

- [ ] ✅ Modèle TFLite chargé correctement
- [ ] ✅ Les 10 champs utilisateur sont collectés
- [ ] ✅ Les 6 features auto sont calculées
- [ ] ✅ Encodage des catégories fonctionne
- [ ] ✅ Normalisation appliquée
- [ ] ✅ Prédiction retourne une probabilité 0-1
- [ ] ✅ Affichage du résultat clair et coloré
- [ ] ✅ Gestion des erreurs implémentée
- [ ] ✅ Tests unitaires passent
- [ ] ✅ Testé sur vrais cas patients
- [ ] ✅ Performance acceptable (< 100ms)
- [ ] ✅ Fonctionne hors ligne

---

## 🚀 Bon courage pour l'intégration !

Ce guide devrait vous permettre d'intégrer le modèle rapidement. N'hésitez pas à revenir vers nous pour toute question ! 💪

**Dernière mise à jour** : 08/11/2025
