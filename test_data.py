# -*- coding: utf-8 -*-
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("Data Loading Test")
print("=" * 60)

try:
    import pandas as pd
    print("OK: pandas imported")
except ImportError as e:
    print(f"ERROR: pandas import failed: {e}")
    sys.exit(1)

try:
    from web.config import SUBWAY_CSV, UNIVERSITY_CSV
    print("OK: Config loaded")
    print(f"  SUBWAY_CSV: {SUBWAY_CSV}")
    print(f"  UNIVERSITY_CSV: {UNIVERSITY_CSV}")
except Exception as e:
    print(f"ERROR: Config load failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTrying to read CSV file...")

try:
    print(f"\nTrying gbk encoding: {SUBWAY_CSV}")
    df = pd.read_csv(SUBWAY_CSV, header=None, names=['city', 'line', 'station'], encoding='gbk')
    print(f"OK: gbk encoding read success!")
    print(f"  Total rows: {len(df)}")
    print(f"  First 5 rows:")
    print(df.head().to_string())
except Exception as e:
    print(f"ERROR: gbk encoding failed: {e}")
    try:
        print(f"\nTrying utf-8 encoding: {SUBWAY_CSV}")
        df = pd.read_csv(SUBWAY_CSV, header=None, names=['city', 'line', 'station'], encoding='utf-8')
        print(f"OK: utf-8 encoding read success!")
        print(f"  Total rows: {len(df)}")
    except Exception as e2:
        print(f"ERROR: utf-8 encoding failed: {e2}")
        
        try:
            print(f"\nTrying with encoding errors ignored...")
            df = pd.read_csv(SUBWAY_CSV, header=None, names=['city', 'line', 'station'], encoding_errors='ignore')
            print(f"OK: Read with ignored errors!")
            print(f"  Total rows: {len(df)}")
        except Exception as e3:
            print(f"ERROR: All encoding attempts failed: {e3}")
            sys.exit(1)

print("\n" + "=" * 60)
print("Testing data_loader module...")
print("=" * 60)

try:
    from web.data_loader import data
    print(f"OK: data_loader loaded!")
    print(f"  City count: {len(data.get_all_cities())}")
    print(f"  Some cities: {data.get_all_cities()[:5]}")
    
    df_city = data.df_city
    print(f"\n  City line stats (top 5):")
    print(df_city.head().to_string())
    
except Exception as e:
    print(f"ERROR: data_loader load failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("All tests passed!")
print("=" * 60)
