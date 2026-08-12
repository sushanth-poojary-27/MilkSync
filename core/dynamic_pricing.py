def calculate_milk_rate(fat_pct: float, snf_pct: float, base_rate: float = 35.0) -> float:
    """Calculates dynamic rate per liter based on Fat % and SNF %."""
    fat_delta = fat_pct - 3.5
    snf_delta = snf_pct - 8.0
    
    fat_adjustment = fat_delta * 4.0
    snf_adjustment = snf_delta * 2.0
    
    calculated_rate = base_rate + fat_adjustment + snf_adjustment
    return max(25.0, round(calculated_rate, 2))

def calculate_payout(liters: float, rate_per_liter: float) -> float:
    """Calculates total net payout."""
    return round(liters * rate_per_liter, 2)