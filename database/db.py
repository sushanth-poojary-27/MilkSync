import os
import pandas as pd

DATA_DIR = "data"

def init_storage():
    """Creates the local data directory if it does not exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_or_seed(filename: str, seed_data: list) -> pd.DataFrame:
    """Loads dataset from local CSV file or initializes it with seed data."""
    init_storage()
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        if 'phone_number' in df.columns:
            df['phone_number'] = df['phone_number'].astype(str)
        return df
    else:
        df = pd.DataFrame(seed_data)
        df.to_csv(filepath, index=False)
        return df

def save_table(df: pd.DataFrame, filename: str):
    """Saves DataFrame permanently to local CSV storage."""
    init_storage()
    filepath = os.path.join(DATA_DIR, filename)
    df.to_csv(filepath, index=False)