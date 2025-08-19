import numpy as np
import logging

logger = logging.getLogger(__name__)

class SlippageModel:
    """Model for estimating slippage."""
    
    def __init__(self):
        """Initialize the slippage model."""
        self.base_slippage = 0.0001  # Base slippage as a fraction
        
    def predict_slippage(self, quantity, orderbook, side):
        """
        Predict slippage for a trade.
        
        Args:
            quantity: Amount to trade
            orderbook: OrderBook object
            side: 'buy' or 'sell'
            
        Returns:
            Estimated slippage as a fraction
        """
        try:
            if orderbook.depth == 0:
                logger.warning("Empty orderbook, using default slippage")
                return self.base_slippage
                
            # Get VWAP price
            vwap = orderbook.get_vwap(side, quantity)
            
            if vwap is None or orderbook.mid_price is None:
                logger.warning("Could not calculate VWAP or mid price, using default slippage")
                return self.base_slippage
                
            # Calculate slippage as the difference between VWAP and mid price
            if side.lower() == 'buy':
                slippage = (vwap - orderbook.mid_price) / orderbook.mid_price
            else:  # sell
                slippage = (orderbook.mid_price - vwap) / orderbook.mid_price
                
            # Ensure slippage is non-negative
            slippage = max(0, slippage)
            
            return slippage
            
        except Exception as e:
            logger.error(f"Error predicting slippage: {e}")
            return self.base_slippage