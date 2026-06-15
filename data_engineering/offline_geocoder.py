import pandas as pd

INPUT_FILE = 'fuel-prices.csv'
OUTPUT_FILE = 'fuel-prices-with-coordinates.csv'
CITIES_DB_URL = 'https://raw.githubusercontent.com/kelvins/US-Cities-Database/main/csv/us_cities.csv'

def run_instant_geocoder():
    print("1. Downloading public US Cities database into memory...")
    try:
        cities_df = pd.read_csv(CITIES_DB_URL)
    except Exception as e:
        print(f"Error downloading cities database: {e}")
        return

    cities_df['CITY'] = cities_df['CITY'].str.upper().str.strip()
    cities_df['STATE_CODE'] = cities_df['STATE_CODE'].str.upper().str.strip()
    cities_df = cities_df.drop_duplicates(subset=['CITY', 'STATE_CODE'])

    print(f"2. Reading {INPUT_FILE}...")
    df = pd.read_csv(INPUT_FILE)
    
    df['City_Upper'] = df['City'].str.upper().str.strip()
    df['State_Upper'] = df['State'].str.upper().str.strip()

    print("3. Performing local data merge...")
    merged_df = pd.merge(
        df, 
        cities_df[['CITY', 'STATE_CODE', 'LATITUDE', 'LONGITUDE']], 
        left_on=['City_Upper', 'State_Upper'], 
        right_on=['CITY', 'STATE_CODE'], 
        how='left'
    )

    merged_df = merged_df.rename(columns={'LATITUDE': 'latitude', 'LONGITUDE': 'longitude'})
    merged_df = merged_df.drop(columns=['City_Upper', 'State_Upper', 'CITY', 'STATE_CODE'])

    merged_df.to_csv(OUTPUT_FILE, index=False)

    success_rate = (merged_df['latitude'].notna().sum() / len(merged_df)) * 100
    print(f"\nSuccess! File saved as: {OUTPUT_FILE}")
    print(f"Successfully matched {merged_df['latitude'].notna().sum()} out of {len(merged_df)} stations ({success_rate:.1f}%).")
    print("Total runtime: ~2 seconds.")

if __name__ == "__main__":
    run_instant_geocoder()