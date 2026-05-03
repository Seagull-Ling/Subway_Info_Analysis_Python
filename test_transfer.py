# -*- coding: utf-8 -*-
import sys
from pathlib import Path
import json

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

print("Testing transfer stations API...")

from web.data_loader import data

transfers = data.get_transfer_stations()
print(f"Type of transfers: {type(transfers)}")
print(f"Transfers shape: {transfers.shape}")
print(f"Transfers columns: {transfers.columns.tolist()}")
print(f"Head of transfers:")
print(transfers.head())

print("\n\nTrying groupby...")
try:
    transfer_stats = transfers.groupby('line').count().reset_index()
    print(f"Transfer stats shape: {transfer_stats.shape}")
    print(f"Transfer stats columns: {transfer_stats.columns.tolist()}")
    print(f"Transfer stats:")
    print(transfer_stats)
    
    print("\n\nTrying to rename columns...")
    transfer_stats.columns = ['transfer_level', 'count', 'extra']
    print(f"After rename, columns: {transfer_stats.columns.tolist()}")
    print(transfer_stats)
    
    # Keep only needed columns
    transfer_stats = transfer_stats[['transfer_level', 'count']]
    print(f"\nAfter filter:")
    print(transfer_stats)
    
except Exception as e:
    print(f"Error in groupby: {e}")
    import traceback
    traceback.print_exc()

print("\n\nTrying to_dict...")
try:
    records = transfer_stats.to_dict('records')
    print(f"Records type: {type(records)}")
    print(f"Records: {records}")
    
    # Check types
    for i, r in enumerate(records):
        print(f"\nRecord {i}:")
        for k, v in r.items():
            print(f"  {k}: {v} (type: {type(v)})")
            
    # Try JSON serialization
    print("\n\nTrying JSON serialization...")
    import numpy as np
    
    def convert_np_types(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return obj
    
    converted_records = []
    for r in records:
        converted = {k: convert_np_types(v) for k, v in r.items()}
        converted_records.append(converted)
    
    print(f"Converted records: {converted_records}")
    
    json_str = json.dumps({
        "total_transfers": int(len(transfers)),
        "by_level": converted_records
    })
    print(f"\nJSON: {json_str}")
    print("SUCCESS!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
