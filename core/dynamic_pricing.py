def calculate_milk_rate(fat_pct: float, snf_pct: float, base_rate: float = 35.0) -> tuple[float, float]:
    """
    Calculates dynamic payout rate per liter based on Fat % and SNF % quality parameters.
    
    Formula:
    - Baseline: 3.5% Fat, 8.0% SNF @ base_rate (e.g., ₹35/L)
    - Fat Bonus/Penalty: ±₹4.00 per 1.0% deviation from baseline
    - SNF Bonus/Penalty: ±₹2.00 per 1.0% deviation from baseline
    - Floor Price: Minimum ₹25.00/L
    """
    fat_delta = fat_pct - 3.5
    snf_delta = snf_pct - 8.0
    
    fat_adjustment = fat_delta * 4.0
    snf_adjustment = snf_delta * 2.0
    
    calculated_rate = base_rate + fat_adjustment + snf_adjustment
    final_rate = max(25.0, round(calculated_rate, 2))
    
    return final_rate

def calculate_payout(liters: float, rate_per_liter: float) -> float:
    """Calculates total transaction payout."""
    return round(liters * rate_per_liter, 2)