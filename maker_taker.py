import numpy as np
import logging
from sklearn.linear_model import LogisticRegression

logger = logging.getLogger(__name__)

class MakerTakerModel:
    """Model for estimating maker/taker proportions."""
    
    def __init__(self):
        """Initialize the maker/taker model."""
        # Default maker/taker proportions for different order types
        self.default_proportions = {
            "Market": 0.0,     # 0% maker, 100% taker
            "Limit": 0.5,      # 50% maker, 50% taker
            "Post-Only": 1.0   # 100% maker, 0% taker
        }
        self.model = LogisticRegression()
        self.historical_data = []  # List of (features, maker_ratio) tuples
        self.max_history = 1000  # Maximum number of historical data points to keep
        self.trained = False
        
    def predict_maker_proportion(self, order_type, price_level=None, mid_price=None):
        """
        Predict the proportion of an order that will be executed as maker.
        
        Args:
            order_type: Type of order (Market, Limit, Post-Only)
            price_level: Limit price level (optional)
            mid_price: Current mid price (optional)
            
        Returns:
            Proportion of order expected to be executed as maker (0.0 to 1.0)
        """
        try:
            # For market orders, always taker
            if order_type == "Market":
                return 0.0
                
            # For post-only orders, always maker
            if order_type == "Post-Only":
                return 1.0
                
            # For limit orders, estimate based on price level
            if order_type == "Limit" and price_level is not None and mid_price is not None:
                # If limit price is better than mid price, likely to be taker
                if price_level >= mid_price:
                    return 0.2  # 20% maker, 80% taker
                else:
                    # The further from mid price, the more likely to be maker
                    distance = (mid_price - price_level) / mid_price
                    maker_proportion = min(0.9, 0.5 + distance * 10)
                    return maker_proportion
                    
            # Default to predefined proportions
            return self.default_proportions.get(order_type, 0.5)
            
        except Exception as e:
            logger.error(f"Error predicting maker proportion: {e}")
            return 0.5  # Default to 50/50
        
    def extract_features(self, orderbook, quantity, volatility):
        """Extract features from orderbook data for prediction."""
        if orderbook.mid_price is None or orderbook.depth == 0:
            return np.zeros(5)  # Default feature vector
            
        # Calculate market depth metrics
        depth_metrics = orderbook.calculate_market_depth()
        
        # Create feature vector
        features = np.array([
            orderbook.spread / orderbook.mid_price if orderbook.mid_price > 0 else 0,  # Normalized spread
            depth_metrics["bid_ask_ratio"],  # Bid/ask volume ratio
            quantity / depth_metrics["total_bid_volume"] if depth_metrics["total_bid_volume"] > 0 else 1,  # Normalized quantity (buy)
            quantity / depth_metrics["total_ask_volume"] if depth_metrics["total_ask_volume"] > 0 else 1,  # Normalized quantity (sell)
            volatility  # Market volatility
        ])
        
        return features
        
    def add_historical_data(self, features, maker_ratio):
        """Add a new data point to the historical data."""
        self.historical_data.append((features, maker_ratio))
        if len(self.historical_data) > self.max_history:
            self.historical_data.pop(0)  # Remove oldest data point
            
    def train_model(self):
        """Train the logistic regression model using historical data."""
        if len(self.historical_data) < 10:
            logger.warning("Not enough data to train maker/taker model")
            return False
            
        X = np.array([features for features, _ in self.historical_data])
        y = np.array([ratio for _, ratio in self.historical_data])
        
        try:
            self.model.fit(X, y)
            self.trained = True
            return True
        except Exception as e:
            logger.error(f"Error training maker/taker model: {e}")
            return False
            
    def predict_maker_taker_ratio(self, features):
        """
        Predict the maker/taker ratio for given features.
        
        Returns a value between 0 (all taker) and 1 (all maker).
        """
        if not self.trained or len(self.historical_data) < 10:
            # Default to 0 for market orders (all taker)
            return 0.0
            
        try:
            # Reshape features for prediction
            X = features.reshape(1, -1)
            prediction = self.model.predict_proba(X)[0][1]  # Probability of class 1 (maker)
            return prediction
        except Exception as e:
            logger.error(f"Error predicting maker/taker ratio: {e}")
            return 0.0  # Default to all taker