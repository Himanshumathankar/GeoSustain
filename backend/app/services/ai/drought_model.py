"""
Drought Prediction Service using LSTM Neural Network
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import date, datetime, timedelta
import logging
import pickle
import os

logger = logging.getLogger(__name__)

# TensorFlow imports (conditional for deployment flexibility)
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
    from tensorflow.keras.optimizers import Adam
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    logger.warning("TensorFlow not available. DroughtPredictionService will use fallback methods.")


class DroughtPredictionService:
    """
    LSTM-based drought prediction service.
    
    Uses historical NDVI, precipitation, temperature, and soil moisture data
    to predict drought conditions for the next 30/60/90 days.
    """
    
    # Feature names for the model
    FEATURES = ['ndvi', 'precipitation', 'temperature', 'soil_moisture', 
                'evapotranspiration', 'ndvi_trend', 'precip_deficit']
    
    # Drought severity categories based on predicted drought index
    DROUGHT_CATEGORIES = {
        'D0': {'range': (0, 0.2), 'name': 'Abnormally Dry', 'color': '#FFFF00'},
        'D1': {'range': (0.2, 0.4), 'name': 'Moderate Drought', 'color': '#FCD37F'},
        'D2': {'range': (0.4, 0.6), 'name': 'Severe Drought', 'color': '#FFAA00'},
        'D3': {'range': (0.6, 0.8), 'name': 'Extreme Drought', 'color': '#E60000'},
        'D4': {'range': (0.8, 1.0), 'name': 'Exceptional Drought', 'color': '#730000'}
    }
    
    # Sequence length for LSTM (days of historical data)
    SEQUENCE_LENGTH = 90
    
    # Prediction horizons
    PREDICTION_HORIZONS = [30, 60, 90]  # days
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize the drought prediction service.
        
        Args:
            model_path: Path to pre-trained model file
        """
        self.model = None
        self.scaler = None
        self.model_path = model_path or os.path.join(
            os.path.dirname(__file__), 'models', 'drought_lstm.h5'
        )
        self.scaler_path = model_path.replace('.h5', '_scaler.pkl') if model_path else os.path.join(
            os.path.dirname(__file__), 'models', 'drought_scaler.pkl'
        )
        
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained model if available"""
        if not TF_AVAILABLE:
            logger.warning("TensorFlow not available, using fallback prediction")
            return
            
        try:
            if os.path.exists(self.model_path):
                self.model = load_model(self.model_path)
                logger.info(f"Loaded drought prediction model from {self.model_path}")
            
            if os.path.exists(self.scaler_path):
                with open(self.scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info("Loaded feature scaler")
                
        except Exception as e:
            logger.warning(f"Could not load pre-trained model: {e}")
    
    def build_model(
        self,
        n_features: int = 7,
        n_outputs: int = 3
    ) -> Optional['keras.Model']:
        """
        Build LSTM model architecture.
        
        Args:
            n_features: Number of input features
            n_outputs: Number of prediction horizons
            
        Returns:
            Keras Sequential model
        """
        if not TF_AVAILABLE:
            return None
            
        model = Sequential([
            # First LSTM layer with return sequences for stacking
            LSTM(128, return_sequences=True, 
                 input_shape=(self.SEQUENCE_LENGTH, n_features)),
            BatchNormalization(),
            Dropout(0.3),
            
            # Second LSTM layer
            LSTM(64, return_sequences=True),
            BatchNormalization(),
            Dropout(0.3),
            
            # Third LSTM layer
            LSTM(32, return_sequences=False),
            BatchNormalization(),
            Dropout(0.2),
            
            # Dense layers for prediction
            Dense(64, activation='relu'),
            Dropout(0.2),
            Dense(32, activation='relu'),
            
            # Output layer (drought index for each horizon)
            Dense(n_outputs, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        epochs: int = 100,
        batch_size: int = 32
    ) -> Dict[str, Any]:
        """
        Train the LSTM model.
        
        Args:
            X_train: Training features (samples, timesteps, features)
            y_train: Training targets (samples, horizons)
            X_val: Validation features
            y_val: Validation targets
            epochs: Maximum training epochs
            batch_size: Batch size for training
            
        Returns:
            Training history and metrics
        """
        if not TF_AVAILABLE:
            return {'error': 'TensorFlow not available'}
        
        if self.model is None:
            self.model = self.build_model(
                n_features=X_train.shape[2],
                n_outputs=y_train.shape[1]
            )
        
        # Callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            ModelCheckpoint(
                self.model_path,
                monitor='val_loss',
                save_best_only=True
            )
        ]
        
        # Train
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate
        val_loss, val_mae = self.model.evaluate(X_val, y_val)
        
        return {
            'history': history.history,
            'val_loss': float(val_loss),
            'val_mae': float(val_mae),
            'model_path': self.model_path
        }
    
    def predict(
        self,
        time_series_data: List[Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Predict drought conditions.
        
        Args:
            time_series_data: List of daily observations with features
                              Must have at least SEQUENCE_LENGTH entries
                              
        Returns:
            Predictions for 30, 60, 90 day horizons
        """
        # Validate input length
        if len(time_series_data) < self.SEQUENCE_LENGTH:
            return {
                'error': f'Requires at least {self.SEQUENCE_LENGTH} days of data'
            }
        
        # Use last SEQUENCE_LENGTH days
        recent_data = time_series_data[-self.SEQUENCE_LENGTH:]
        
        # Extract features
        X = self._prepare_features(recent_data)
        
        if self.model is not None and TF_AVAILABLE:
            # Use trained model
            predictions = self.model.predict(X[np.newaxis, :, :])
            drought_indices = predictions[0]
        else:
            # Fallback: rule-based prediction
            drought_indices = self._fallback_predict(recent_data)
        
        # Create response with predictions for each horizon
        results = {
            'predictions': [],
            'overall_risk': self._calculate_overall_risk(drought_indices),
            'generated_at': datetime.utcnow().isoformat()
        }
        
        for i, horizon in enumerate(self.PREDICTION_HORIZONS):
            drought_index = float(drought_indices[i])
            category = self._get_drought_category(drought_index)
            
            results['predictions'].append({
                'horizon_days': horizon,
                'target_date': (date.today() + timedelta(days=horizon)).isoformat(),
                'drought_index': round(drought_index, 4),
                'category': category['name'],
                'category_code': self._get_category_code(drought_index),
                'color': category['color'],
                'confidence': self._calculate_confidence(recent_data)
            })
        
        return results
    
    def _prepare_features(self, data: List[Dict[str, float]]) -> np.ndarray:
        """Prepare feature array from time series data"""
        features = []
        
        for entry in data:
            row = []
            for feature in self.FEATURES:
                value = entry.get(feature, 0)
                row.append(value if value is not None else 0)
            features.append(row)
        
        X = np.array(features)
        
        # Normalize if scaler available
        if self.scaler is not None:
            original_shape = X.shape
            X_flat = X.reshape(-1, X.shape[-1])
            X_scaled = self.scaler.transform(X_flat)
            X = X_scaled.reshape(original_shape)
        else:
            # Simple normalization
            X = (X - np.mean(X, axis=0)) / (np.std(X, axis=0) + 1e-8)
        
        return X
    
    def _fallback_predict(self, data: List[Dict[str, float]]) -> np.ndarray:
        """
        Rule-based fallback prediction when model is not available.
        
        Uses:
        - NDVI trend (declining = higher drought risk)
        - Precipitation deficit
        - Temperature anomalies
        """
        # Calculate indicators
        ndvi_values = [d.get('ndvi', 0.5) for d in data]
        precip_values = [d.get('precipitation', 50) for d in data]
        
        # NDVI trend (slope of last 30 days)
        if len(ndvi_values) >= 30:
            recent_ndvi = ndvi_values[-30:]
            ndvi_slope = (recent_ndvi[-1] - recent_ndvi[0]) / 30
            ndvi_trend_factor = max(0, min(1, -ndvi_slope * 10 + 0.5))
        else:
            ndvi_trend_factor = 0.5
        
        # Current NDVI stress
        current_ndvi = ndvi_values[-1] if ndvi_values else 0.5
        ndvi_stress = max(0, min(1, 1 - (current_ndvi / 0.6)))
        
        # Precipitation deficit
        recent_precip = np.mean(precip_values[-30:]) if precip_values else 50
        normal_precip = 50  # Assume 50mm as normal monthly precipitation
        precip_deficit = max(0, min(1, (normal_precip - recent_precip) / normal_precip))
        
        # Combined drought index
        base_index = (ndvi_stress * 0.4 + precip_deficit * 0.4 + ndvi_trend_factor * 0.2)
        
        # Generate predictions for different horizons with increasing uncertainty
        predictions = [
            base_index,
            base_index * 1.1,  # Slightly higher for 60-day
            base_index * 1.2   # Higher for 90-day
        ]
        
        return np.clip(predictions, 0, 1)
    
    def _get_drought_category(self, drought_index: float) -> Dict[str, Any]:
        """Get drought category based on index value"""
        for code, info in self.DROUGHT_CATEGORIES.items():
            min_val, max_val = info['range']
            if min_val <= drought_index < max_val:
                return info
        return self.DROUGHT_CATEGORIES['D4']
    
    def _get_category_code(self, drought_index: float) -> str:
        """Get drought category code"""
        for code, info in self.DROUGHT_CATEGORIES.items():
            min_val, max_val = info['range']
            if min_val <= drought_index < max_val:
                return code
        return 'D4'
    
    def _calculate_overall_risk(self, drought_indices: np.ndarray) -> str:
        """Calculate overall risk level from predictions"""
        avg_index = np.mean(drought_indices)
        
        if avg_index < 0.2:
            return 'Low'
        elif avg_index < 0.4:
            return 'Moderate'
        elif avg_index < 0.6:
            return 'High'
        else:
            return 'Critical'
    
    def _calculate_confidence(self, data: List[Dict[str, float]]) -> float:
        """
        Calculate prediction confidence based on data quality.
        
        Factors:
        - Data completeness
        - Data recency
        - Feature availability
        """
        # Check data completeness
        completeness_scores = []
        for entry in data[-30:]:  # Focus on recent data
            available = sum(1 for f in self.FEATURES if entry.get(f) is not None)
            completeness_scores.append(available / len(self.FEATURES))
        
        completeness = np.mean(completeness_scores) if completeness_scores else 0.5
        
        # Data length factor
        length_factor = min(1, len(data) / self.SEQUENCE_LENGTH)
        
        # Overall confidence
        confidence = (completeness * 0.6 + length_factor * 0.4) * 100
        
        return round(min(confidence, 95), 1)  # Cap at 95%
    
    @classmethod
    def prepare_training_data(
        cls,
        historical_data: List[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare training data from historical observations.
        
        Args:
            historical_data: List of daily observations with actual drought outcomes
            
        Returns:
            X (features) and y (targets) arrays
        """
        X_sequences = []
        y_targets = []
        
        # Need SEQUENCE_LENGTH + max prediction horizon of data
        min_length = cls.SEQUENCE_LENGTH + max(cls.PREDICTION_HORIZONS)
        
        if len(historical_data) < min_length:
            raise ValueError(f"Need at least {min_length} days of data")
        
        # Create sliding window sequences
        for i in range(len(historical_data) - min_length):
            # Input sequence
            sequence_data = historical_data[i:i + cls.SEQUENCE_LENGTH]
            X = []
            for entry in sequence_data:
                row = [entry.get(f, 0) for f in cls.FEATURES]
                X.append(row)
            X_sequences.append(X)
            
            # Target values (drought indices at different horizons)
            targets = []
            for horizon in cls.PREDICTION_HORIZONS:
                target_idx = i + cls.SEQUENCE_LENGTH + horizon - 1
                if target_idx < len(historical_data):
                    target_entry = historical_data[target_idx]
                    targets.append(target_entry.get('drought_index', 0))
                else:
                    targets.append(0)
            y_targets.append(targets)
        
        return np.array(X_sequences), np.array(y_targets)
