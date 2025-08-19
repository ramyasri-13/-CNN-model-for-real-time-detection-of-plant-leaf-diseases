import logging

logger = logging.getLogger(__name__)

class FeeModel:
    """Model for calculating trading fees."""
    
    def __init__(self):
        """Initialize the fee model with fee tiers."""
        # Fee structure for different exchanges and tiers
        self.fee_structure = {
            "OKX": {
                "VIP 0": {"maker": 0.0008, "taker": 0.0010},
                "VIP 1": {"maker": 0.0007, "taker": 0.0009},
                "VIP 2": {"maker": 0.0005, "taker": 0.0008},
                "VIP 3": {"maker": 0.0003, "taker": 0.0007},
                "VIP 4": {"maker": 0.0000, "taker": 0.0005}
            },
            "Binance": {
                "VIP 0": {"maker": 0.0010, "taker": 0.0010},
                "VIP 1": {"maker": 0.0008, "taker": 0.0010},
                "VIP 2": {"maker": 0.0006, "taker": 0.0008},
                "VIP 3": {"maker": 0.0004, "taker": 0.0007},
                "VIP 4": {"maker": 0.0002, "taker": 0.0006}
            },
            "Coinbase": {
                "VIP 0": {"maker": 0.0040, "taker": 0.0060},
                "VIP 1": {"maker": 0.0035, "taker": 0.0050},
                "VIP 2": {"maker": 0.0025, "taker": 0.0040},
                "VIP 3": {"maker": 0.0015, "taker": 0.0030},
                "VIP 4": {"maker": 0.0010, "taker": 0.0020}
            }
        }
        
        # Create alternative mappings for tiers without spaces
        self._create_alternative_tier_mappings()
        
    def _create_alternative_tier_mappings(self):
        """Create alternative mappings for tier names (with and without spaces)."""
        for exchange in self.fee_structure:
            # Create a copy of the original tiers
            original_tiers = dict(self.fee_structure[exchange])
            
            # Add alternative tier names (without spaces)
            for tier in original_tiers:
                # Create alternative tier name (remove spaces)
                alt_tier = tier.replace(" ", "")
                
                # Add to fee structure if it doesn't already exist
                if alt_tier != tier and alt_tier not in self.fee_structure[exchange]:
                    self.fee_structure[exchange][alt_tier] = original_tiers[tier]
        
    def calculate_fees(self, exchange, tier, order_type):
        """
        Calculate the fee for a trade.
        
        Args:
            exchange: Exchange name
            tier: Fee tier
            order_type: Type of order (Market, Limit, Post-Only)
            
        Returns:
            Fee as a fraction (e.g., 0.001 for 0.1%)
        """
        try:
            # Default to OKX VIP 0 if exchange or tier not found
            if exchange not in self.fee_structure:
                logger.warning(f"Exchange {exchange} not found, using OKX")
                exchange = "OKX"
                
            if tier not in self.fee_structure[exchange]:
                # Try to normalize the tier format (add space if missing)
                if tier.startswith("VIP") and len(tier) > 3:
                    normalized_tier = f"VIP {tier[3:]}"
                    if normalized_tier in self.fee_structure[exchange]:
                        tier = normalized_tier
                    else:
                        logger.warning(f"Tier {tier} not found for {exchange}, using VIP 0")
                        tier = "VIP 0"
                else:
                    logger.warning(f"Tier {tier} not found for {exchange}, using VIP 0")
                    tier = "VIP 0"
                
            # Determine if maker or taker fee applies
            if order_type == "Post-Only":
                fee_type = "maker"
            elif order_type == "Market":
                fee_type = "taker"
            else:  # Limit order - assume 50% maker, 50% taker
                maker_fee = self.fee_structure[exchange][tier]["maker"]
                taker_fee = self.fee_structure[exchange][tier]["taker"]
                return (maker_fee + taker_fee) / 2
                
            return self.fee_structure[exchange][tier][fee_type]
            
        except Exception as e:
            logger.error(f"Error calculating fees: {e}")
            return 0.001  # Default to 0.1% fee