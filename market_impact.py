import numpy as np
import logging

logger = logging.getLogger(__name__)

class MarketImpactModel:
    """Model for estimating market impact of trades."""
    
    def __init__(self):
        """Initialize the market impact model."""
        self.base_impact = 0.0001  # Base impact as a fraction of price
        
    def predict_impact(self, quantity, orderbook, volatility=0.01):
        """
        Predict the market impact of a trade.
        
        Args:
            quantity: Amount to trade
            orderbook: OrderBook object
            volatility: Market volatility (default: 0.01)
            
        Returns:
            Estimated market impact as a fraction
        """
        try:
            if orderbook.depth == 0:
                logger.warning("Empty orderbook, using default impact")
                return self.base_impact
                
            # Calculate market depth
            depth_metrics = orderbook.calculate_market_depth(price_levels=10)
            
            # Get total volume on the relevant side
            total_volume = depth_metrics["total_ask_volume"]
            
            if total_volume <= 0:
                logger.warning("No volume in orderbook, using default impact")
                return self.base_impact
                
            # Calculate volume ratio (trade size / market depth)
            volume_ratio = min(quantity / total_volume, 1.0)
            
            # Square root model with volatility adjustment
            # Impact = k * volatility * sqrt(volume_ratio)
            k = 0.5  # Scaling factor
            impact = k * volatility * np.sqrt(volume_ratio)
            
            # Ensure impact is reasonable
            impact = min(impact, 0.05)  # Cap at 5%
            
            return impact
            
        except Exception as e:
            logger.error(f"Error predicting market impact: {e}")
            return self.base_impact