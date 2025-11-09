# 🚀 DÉMARRAGE RAPIDE - INTÉGRATION MOBILE EN 5 MINUTES

## 📦 Fichiers fournis

Vous avez reçu un dossier avec ces fichiers :

```
📁 Startup_code/
├── 🤖 FICHIERS DU MODÈLE (à copier dans votre app)
│   ├── hospitalisation_model.tflite    ← Modèle (10.86 KB)
│   ├── label_encoders.json             ← Encodages des catégories (1.42 KB)
│   ├── scaler_params.json              ← Paramètres de normalisation (1 KB)
│   └── feature_names.json              ← Liste des features (0.25 KB)
│
└── 📚 DOCUMENTATION
    ├── README_INTEGRATION.md           ← CE FICHIER (démarrage rapide)
    ├── GUIDE_INTEGRATION_MOBILE.md     ← Guide complet et détaillé
    └── exemple_integration_mobile.py   ← Code d'exemple Python
```

**Taille totale : ~15 KB** (très léger !)

---

## ⚡ Intégration en 5 étapes

### 1️⃣ Installer TensorFlow Lite

#### Android (Kotlin/Java)
```gradle
// build.gradle (app)
dependencies {
    implementation 'org.tensorflow:tensorflow-lite:2.13.0'
}
```

#### iOS (Swift)
```ruby
# Podfile
pod 'TensorFlowLiteSwift'
```

#### Flutter
```yaml
# pubspec.yaml
dependencies:
  tflite_flutter: ^0.10.0
```

---

### 2️⃣ Copier les fichiers dans votre projet

Copiez ces 4 fichiers dans les assets de votre app :
- ✅ `hospitalisation_model.tflite`
- ✅ `label_encoders.json`
- ✅ `scaler_params.json`
- ✅ `feature_names.json`

---

### 3️⃣ Créer l'interface utilisateur

Formulaire avec **10 champs** à remplir :

| Champ | Type | Valeurs possibles |
|-------|------|-------------------|
| DEPARTEMENT | Liste | Pédiatrie, Traumatologie, Médecine, Chirurgie, Autre |
| CATEGORIE | Liste | Urgence, Consultation |
| GENRE | Boutons | M, F |
| ASSURANCE | Liste | CNSS, Privée, Mutuelle, Aucune |
| CAUSE CONSULTATION | Liste | Traumatisme, Maladie, Fièvre, Douleur, Accident, Autre |
| MECANISME | Liste | Accident, Chute, Naturel, Agression, Autre |
| ORIGINE | Liste | Domicile, Transfert, Ambulance, Police, Autre |
| LIEU | Liste | Maison, Travail, Route, École, Autre |
| AGE (année) | Nombre | 0-120 |
| AGE (mois) | Nombre | 0-11 |

---

### 4️⃣ Implémenter la prédiction

#### A. Charger les fichiers JSON

```javascript
// Charger les encodeurs
const encoders = await loadJSON('label_encoders.json');

// Charger les paramètres du scaler
const scalerParams = await loadJSON('scaler_params.json');
```

#### B. Calculer les features automatiques

```javascript
function calculateAutoFeatures(ageAnnee) {
    const now = new Date();
    
    // Groupe d'âge
    let groupeAge;
    if (ageAnnee <= 1) groupeAge = "Nourrisson";
    else if (ageAnnee <= 5) groupeAge = "Enfant";
    else if (ageAnnee <= 12) groupeAge = "Pré-ado";
    else if (ageAnnee <= 18) groupeAge = "Ado";
    else groupeAge = "Adulte";
    
    return {
        MOIS: now.getMonth() + 1,           // 1-12
        JOUR_SEMAINE: now.getDay(),         // 0-6
        HEURE: now.getHours(),              // 0-23
        EST_WEEKEND: now.getDay() >= 5 ? 1 : 0,
        GROUPE_AGE: groupeAge,
        RISQUE_AGE: (ageAnnee <= 1 || ageAnnee >= 18) ? 1 : 0
    };
}
```

#### C. Encoder et normaliser

```javascript
function preprocessData(patientData) {
    // 1. Encoder les catégories (ordre EXACT)
    const categoricalFeatures = [
        'DEPARTEMENT', 'CATEGORIE', 'GENRE', 'ASSURANCE',
        'CAUSE CONSULTATION', 'MECANISME', 'ORIGINE', 'LIEU', 'GROUPE_AGE'
    ];
    
    const encoded = categoricalFeatures.map(feat => 
        encoders[feat][patientData[feat]]
    );
    
    // 2. Ajouter les numériques
    const numeric = [
        patientData['AGE (année)'],
        patientData['AGE (mois)'],
        patientData.MOIS,
        patientData.JOUR_SEMAINE,
        patientData.HEURE,
        patientData.EST_WEEKEND,
        patientData.RISQUE_AGE
    ];
    
    // 3. Combiner
    const inputArray = [...encoded, ...numeric];
    
    // 4. Normaliser
    const mean = scalerParams.mean;
    const scale = scalerParams.scale;
    const normalized = inputArray.map((val, i) => 
        (val - mean[i]) / scale[i]
    );
    
    return normalized;
}
```

#### D. Faire la prédiction

```javascript
async function predict(patientData) {
    // Calculer les features auto
    const autoFeatures = calculateAutoFeatures(patientData['AGE (année)']);
    Object.assign(patientData, autoFeatures);
    
    // Prétraiter
    const input = preprocessData(patientData);
    
    // Charger et exécuter le modèle TFLite
    const model = await loadTFLiteModel('hospitalisation_model.tflite');
    const output = await model.run(input);
    
    const probability = output[0];
    
    // Interpréter
    let result;
    if (probability < 0.3) {
        result = {
            level: 'FAIBLE',
            color: '#4CAF50',
            icon: '✅',
            message: 'Risque faible d\'hospitalisation'
        };
    } else if (probability < 0.7) {
        result = {
            level: 'MODÉRÉ',
            color: '#FF9800',
            icon: '⚠️',
            message: 'Risque modéré - surveillance recommandée'
        };
    } else {
        result = {
            level: 'ÉLEVÉ',
            color: '#F44336',
            icon: '🚨',
            message: 'Risque élevé - hospitalisation probable'
        };
    }
    
    result.probability = probability;
    result.percentage = (probability * 100).toFixed(1) + '%';
    
    return result;
}
```

---

### 5️⃣ Afficher le résultat

```
┌──────────────────────────────────┐
│   🚨 RISQUE ÉLEVÉ DÉTECTÉ        │
├──────────────────────────────────┤
│                                  │
│  Probabilité: 73.8%              │
│                                  │
│  Recommandation:                 │
│  Hospitalisation probable        │
│  → Préparer une chambre          │
│  → Alerter le médecin            │
│                                  │
└──────────────────────────────────┘
```

---

## 🎨 Codes couleur recommandés

| Niveau | Couleur | Code Hex | Icône |
|--------|---------|----------|-------|
| **FAIBLE** | 🟢 Vert | #4CAF50 | ✅ |
| **MODÉRÉ** | 🟠 Orange | #FF9800 | ⚠️ |
| **ÉLEVÉ** | 🔴 Rouge | #F44336 | 🚨 |

---

## ✅ Checklist de validation

Avant de déployer, testez avec ces cas :

### Cas 1 : Risque FAIBLE
```
DEPARTEMENT: Médecine
CATEGORIE: Consultation
GENRE: M
ASSURANCE: Privée
CAUSE CONSULTATION: Autre
MECANISME: Naturel
ORIGINE: Domicile
LIEU: Maison
AGE (année): 30
AGE (mois): 0

→ Résultat attendu: Probabilité < 30%
```

### Cas 2 : Risque ÉLEVÉ
```
DEPARTEMENT: Pédiatrie
CATEGORIE: Urgence
GENRE: M
ASSURANCE: Aucune
CAUSE CONSULTATION: Fièvre
MECANISME: Naturel
ORIGINE: Ambulance
LIEU: Maison
AGE (année): 0
AGE (mois): 6

→ Résultat attendu: Probabilité > 70%
```

### Cas 3 : Risque MODÉRÉ
```
DEPARTEMENT: Traumatologie
CATEGORIE: Urgence
GENRE: F
ASSURANCE: CNSS
CAUSE CONSULTATION: Traumatisme
MECANISME: Chute
ORIGINE: Domicile
LIEU: Maison
AGE (année): 60
AGE (mois): 0

→ Résultat attendu: Probabilité 30-70%
```

---

## ⚠️ Points d'attention

### ❌ Erreurs fréquentes

1. **Ordre des features incorrect**
   - ✅ Solution : Respecter l'ordre EXACT (9 catégoriques puis 7 numériques)

2. **Oubli de normalisation**
   - ✅ Solution : Toujours appliquer `(valeur - mean) / scale`

3. **Encodage incorrect**
   - ✅ Solution : Utiliser exactement les valeurs de `label_encoders.json`

4. **Type de données incorrect**
   - ✅ Solution : Input doit être float32, shape [1, 16]

### ✅ Bonnes pratiques

- Valider TOUS les champs avant de prédire
- Afficher un message clair si valeur invalide
- Ajouter un disclaimer : "Outil d'aide à la décision"
- Tester avec les 3 cas ci-dessus
- Vérifier que ça fonctionne hors ligne

---

## 📚 Besoin d'aide ?

### Documentation détaillée
👉 Ouvrez `GUIDE_INTEGRATION_MOBILE.md` pour :
- Exemples de code Android (Kotlin)
- Exemples de code iOS (Swift)
- Exemples de code Flutter
- Architecture complète
- FAQ détaillée

### Code d'exemple complet
👉 Regardez `exemple_integration_mobile.py` pour :
- Classe complète HospitalisationPredictor
- Validation des entrées
- Gestion des erreurs
- Tests unitaires

---

## 🎯 Performance du modèle

| Métrique | Valeur | Signification |
|----------|--------|---------------|
| **Recall** | **77.38%** | Détecte 77% des cas nécessitant hospitalisation |
| Accuracy | 70.77% | Précision globale correcte |
| AUC-ROC | 79.29% | Bonne capacité de discrimination |

> 💡 **Important** : Le modèle privilégie le Recall pour ne pas manquer de cas graves (crucial en médecine).

---

## 📞 Support

- 📧 Email : [votre-email@domain.com]
- 💬 Slack : [#hackathon-support]
- 📚 Documentation complète : `GUIDE_INTEGRATION_MOBILE.md`

---

## 🎉 C'est tout !

Vous avez maintenant tout pour intégrer le modèle. Les 5 étapes ci-dessus devraient vous prendre **moins de 2 heures** pour un développeur expérimenté.

**Temps estimé par étape :**
- Étape 1 (TFLite) : 15 min
- Étape 2 (Copier fichiers) : 5 min
- Étape 3 (Interface) : 30 min
- Étape 4 (Prédiction) : 45 min
- Étape 5 (Affichage) : 15 min
- **TOTAL : ~2h**

🚀 **Bon courage et bon hackathon !** 🏆
