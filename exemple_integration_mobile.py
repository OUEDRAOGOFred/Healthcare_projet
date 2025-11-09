"""
EXEMPLE D'INTÉGRATION DU MODÈLE DANS UNE APPLICATION MOBILE
============================================================

Ce fichier contient un exemple complet d'utilisation du modèle
de prédiction d'hospitalisation pour une application mobile.

Auteur: Équipe ML Hackathon
Date: 08/11/2025
"""

import numpy as np
import json
import tensorflow as tf
from datetime import datetime
from sklearn.preprocessing import StandardScaler
import pickle


class HospitalisationPredictor:
    """
    Classe pour prédire le risque d'hospitalisation d'un patient.
    
    Cette classe encapsule toute la logique de preprocessing et de prédiction
    pour faciliter l'intégration dans une application mobile.
    """
    
    def __init__(self, 
                 model_path='hospitalisation_model.tflite',
                 scaler_path='scaler.pkl',
                 encoders_path='label_encoders.json'):
        """
        Initialise le prédicteur.
        
        Args:
            model_path (str): Chemin vers le modèle TFLite
            scaler_path (str): Chemin vers le scaler pickle
            encoders_path (str): Chemin vers les encodeurs JSON
        """
        # Charger le modèle TFLite
        self.interpreter = tf.lite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        
        # Charger le scaler
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
        
        # Charger les encodeurs JSON
        with open(encoders_path, 'r', encoding='utf-8') as f:
            self.label_encoders = json.load(f)
        
        # Ordre des features catégoriques
        self.categorical_features = [
            'DEPARTEMENT', 'CATEGORIE', 'GENRE', 'ASSURANCE',
            'CAUSE CONSULTATION', 'MECANISME', 'ORIGINE', 'LIEU', 'GROUPE_AGE'
        ]
        
        print("✅ Prédicteur initialisé avec succès!")
        print(f"   Modèle: {model_path}")
        print(f"   Input shape: {self.input_details[0]['shape']}")
        print(f"   Output shape: {self.output_details[0]['shape']}")
    
    def calculate_auto_features(self, age_annee):
        """
        Calcule automatiquement les features dérivées.
        
        Args:
            age_annee (int): Âge du patient en années
            
        Returns:
            dict: Dictionnaire avec les features calculées
        """
        now = datetime.now()
        
        # Déterminer le groupe d'âge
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
            'MOIS': now.month,                              # 1-12
            'JOUR_SEMAINE': now.weekday(),                  # 0-6 (0=Lundi)
            'HEURE': now.hour,                              # 0-23
            'EST_WEEKEND': 1 if now.weekday() >= 5 else 0, # 1 si samedi/dimanche
            'GROUPE_AGE': groupe_age,                       # Catégorie d'âge
            'RISQUE_AGE': 1 if (age_annee <= 1 or age_annee >= 18) else 0  # Risque élevé
        }
    
    def encode_categorical_feature(self, feature_name, value):
        """
        Encode une feature catégorique.
        
        Args:
            feature_name (str): Nom de la feature
            value (str): Valeur à encoder
            
        Returns:
            int: Valeur encodée
            
        Raises:
            ValueError: Si la valeur n'est pas dans les valeurs connues
        """
        if feature_name not in self.label_encoders:
            raise ValueError(f"Feature inconnue: {feature_name}")
        
        if value not in self.label_encoders[feature_name]:
            raise ValueError(
                f"Valeur '{value}' inconnue pour {feature_name}. "
                f"Valeurs possibles: {list(self.label_encoders[feature_name].keys())}"
            )
        
        return self.label_encoders[feature_name][value]
    
    def preprocess(self, patient_data):
        """
        Prétraite les données patient pour le modèle.
        
        Args:
            patient_data (dict): Dictionnaire avec les 16 features
            
        Returns:
            numpy.ndarray: Array normalisé [1, 16] prêt pour le modèle
        """
        # Encoder les features catégoriques dans l'ordre
        encoded = []
        for feature in self.categorical_features:
            value = patient_data[feature]
            encoded_value = self.encode_categorical_feature(feature, value)
            encoded.append(encoded_value)
        
        # Ajouter les features numériques dans l'ordre
        numeric = [
            patient_data['AGE (année)'],
            patient_data['AGE (mois)'],
            patient_data['MOIS'],
            patient_data['JOUR_SEMAINE'],
            patient_data['HEURE'],
            patient_data['EST_WEEKEND'],
            patient_data['RISQUE_AGE']
        ]
        
        # Combiner catégoriques + numériques
        input_array = np.array([encoded + numeric], dtype=np.float32)
        
        # Normaliser avec le scaler
        input_scaled = self.scaler.transform(input_array)
        
        return input_scaled.astype(np.float32)
    
    def predict(self, patient_data):
        """
        Fait une prédiction d'hospitalisation.
        
        Args:
            patient_data (dict): Données du patient (10 champs obligatoires)
                Champs requis:
                - DEPARTEMENT
                - CATEGORIE
                - GENRE
                - ASSURANCE
                - CAUSE CONSULTATION
                - MECANISME
                - ORIGINE
                - LIEU
                - AGE (année)
                - AGE (mois)
                
        Returns:
            dict: Résultat de la prédiction avec:
                - probability: Probabilité brute (0.0-1.0)
                - percentage: Pourcentage formaté
                - risk_level: Niveau de risque (FAIBLE/MODÉRÉ/ÉLEVÉ)
                - color: Couleur recommandée (vert/orange/rouge)
                - icon: Icône recommandée
                - message: Message pour l'utilisateur
                - recommendation: Recommandation d'action
        """
        # Ajouter les features auto-calculées
        auto_features = self.calculate_auto_features(patient_data['AGE (année)'])
        patient_data.update(auto_features)
        
        # Prétraiter les données
        preprocessed = self.preprocess(patient_data)
        
        # Faire la prédiction avec TFLite
        self.interpreter.set_tensor(self.input_details[0]['index'], preprocessed)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]['index'])
        
        probability = float(output[0][0])
        
        # Interpréter le résultat
        if probability < 0.3:
            risk_level = "FAIBLE"
            color = "#4CAF50"  # Vert
            icon = "✅"
            message = "Risque faible d'hospitalisation"
            recommendation = "Surveillance standard. Traitement ambulatoire possible."
        elif probability < 0.7:
            risk_level = "MODÉRÉ"
            color = "#FF9800"  # Orange
            icon = "⚠️"
            message = "Risque modéré d'hospitalisation"
            recommendation = "Surveillance accrue recommandée. Préparer une éventuelle admission."
        else:
            risk_level = "ÉLEVÉ"
            color = "#F44336"  # Rouge
            icon = "🚨"
            message = "Risque élevé d'hospitalisation"
            recommendation = "Hospitalisation probable. Préparer immédiatement : chambre, dossier médical, équipe."
        
        return {
            'probability': probability,
            'percentage': f'{probability*100:.1f}%',
            'risk_level': risk_level,
            'color': color,
            'icon': icon,
            'message': message,
            'recommendation': recommendation,
            'timestamp': datetime.now().isoformat()
        }
    
    def validate_input(self, patient_data):
        """
        Valide les données d'entrée.
        
        Args:
            patient_data (dict): Données patient à valider
            
        Returns:
            tuple: (is_valid, error_message)
        """
        required_fields = [
            'DEPARTEMENT', 'CATEGORIE', 'GENRE', 'ASSURANCE',
            'CAUSE CONSULTATION', 'MECANISME', 'ORIGINE', 'LIEU',
            'AGE (année)', 'AGE (mois)'
        ]
        
        # Vérifier que tous les champs requis sont présents
        for field in required_fields:
            if field not in patient_data:
                return False, f"Champ manquant: {field}"
        
        # Valider l'âge
        age_annee = patient_data['AGE (année)']
        age_mois = patient_data['AGE (mois)']
        
        if not isinstance(age_annee, (int, float)) or age_annee < 0 or age_annee > 120:
            return False, "Âge (année) invalide. Doit être entre 0 et 120."
        
        if not isinstance(age_mois, (int, float)) or age_mois < 0 or age_mois > 11:
            return False, "Âge (mois) invalide. Doit être entre 0 et 11."
        
        # Valider les valeurs catégoriques
        categorical_fields = [f for f in required_fields if f not in ['AGE (année)', 'AGE (mois)']]
        for field in categorical_fields:
            value = patient_data[field]
            if field not in self.label_encoders:
                continue
            if value not in self.label_encoders[field]:
                valid_values = list(self.label_encoders[field].keys())
                return False, f"Valeur '{value}' invalide pour {field}. Valeurs possibles: {valid_values}"
        
        return True, "OK"


# ============================================================
# EXEMPLE D'UTILISATION
# ============================================================

if __name__ == "__main__":
    print("="*80)
    print("🏥 EXEMPLE D'UTILISATION DU PRÉDICTEUR D'HOSPITALISATION")
    print("="*80)
    
    # Initialiser le prédicteur
    print("\n1️⃣ Initialisation du prédicteur...")
    predictor = HospitalisationPredictor(
        model_path="hospitalisation_model.tflite",
        scaler_path="scaler.pkl",
        encoders_path="label_encoders.json"
    )
    
    # Exemple de patient
    print("\n2️⃣ Données du patient:")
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
    
    for key, value in patient.items():
        print(f"   {key}: {value}")
    
    # Valider les données
    print("\n3️⃣ Validation des données...")
    is_valid, error_msg = predictor.validate_input(patient)
    if not is_valid:
        print(f"   ❌ Erreur: {error_msg}")
        exit(1)
    print("   ✅ Données valides!")
    
    # Faire la prédiction
    print("\n4️⃣ Prédiction en cours...")
    result = predictor.predict(patient)
    
    # Afficher le résultat
    print("\n" + "="*80)
    print(f"   {result['icon']} RÉSULTAT DE LA PRÉDICTION")
    print("="*80)
    print(f"\n   Probabilité d'hospitalisation: {result['percentage']}")
    print(f"   Niveau de risque: {result['risk_level']}")
    print(f"   \n   💬 Message: {result['message']}")
    print(f"   \n   💡 Recommandation:\n      {result['recommendation']}")
    print(f"   \n   ⏰ Date/Heure: {result['timestamp']}")
    print("\n" + "="*80)
    
    # Tester plusieurs scénarios
    print("\n5️⃣ Test de différents scénarios...")
    print("-" * 80)
    
    scenarios = [
        {
            'name': 'Nourrisson en urgence',
            'data': {
                'DEPARTEMENT': 'Pédiatrie',
                'CATEGORIE': 'Urgence',
                'GENRE': 'F',
                'ASSURANCE': 'CNSS',
                'CAUSE CONSULTATION': 'Fièvre',
                'MECANISME': 'Naturel',
                'ORIGINE': 'Domicile',
                'LIEU': 'Maison',
                'AGE (année)': 0,
                'AGE (mois)': 6
            }
        },
        {
            'name': 'Adulte en consultation',
            'data': {
                'DEPARTEMENT': 'Médecine',
                'CATEGORIE': 'Consultation',
                'GENRE': 'M',
                'ASSURANCE': 'Privée',
                'CAUSE CONSULTATION': 'Autre',
                'MECANISME': 'Naturel',
                'ORIGINE': 'Domicile',
                'LIEU': 'Maison',
                'AGE (année)': 45,
                'AGE (mois)': 0
            }
        },
        {
            'name': 'Traumatologie urgence',
            'data': {
                'DEPARTEMENT': 'Traumatologie',
                'CATEGORIE': 'Urgence',
                'GENRE': 'M',
                'ASSURANCE': 'Aucune',
                'CAUSE CONSULTATION': 'Traumatisme',
                'MECANISME': 'Accident',
                'ORIGINE': 'Ambulance',
                'LIEU': 'Route',
                'AGE (année)': 30,
                'AGE (mois)': 0
            }
        }
    ]
    
    for scenario in scenarios:
        result = predictor.predict(scenario['data'])
        print(f"\n{scenario['name']}:")
        print(f"  {result['icon']} Risque: {result['risk_level']} ({result['percentage']})")
    
    print("\n" + "="*80)
    print("✅ TESTS TERMINÉS AVEC SUCCÈS!")
    print("="*80)
