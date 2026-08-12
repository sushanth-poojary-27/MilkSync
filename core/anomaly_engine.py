def detect_synthetic_milk_anomaly(
    liters: float, 
    fat_pct: float, 
    cattle_count: int, 
    max_daily_yield_per_cow: float = 25.0
) -> dict:
    """
    Mathematical Validation Engine:
    Detects potential synthetic/watered milk by correlating daily collection 
    volume against registered biological cattle capacity and fat metrics.
    """
    biological_limit = cattle_count * max_daily_yield_per_cow
    is_volume_anomaly = liters > biological_limit
    is_quality_anomaly = fat_pct < 2.5
    
    if is_volume_anomaly or is_quality_anomaly:
        reasons = []
        if is_volume_anomaly:
            reasons.append(f"Volume ({liters}L) exceeds biological capacity ({biological_limit}L for {cattle_count} cows)")
        if is_quality_anomaly:
            reasons.append(f"Substandard Fat % ({fat_pct}%) indicates potential dilution")
            
        return {
            "status": "⚠️ High Risk (Anomaly)",
            "flagged": True,
            "reason": " | ".join(reasons)
        }
    
    return {
        "status": "Normal",
        "flagged": False,
        "reason": "Deposit within biological and quality parameters"
    }