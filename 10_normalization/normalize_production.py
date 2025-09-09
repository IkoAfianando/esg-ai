#!/usr/bin/env python3
"""
Production Data Normalization for ESG Analysis
Converts raw APMS timerlogs into standardized production metrics
"""

import json
import pandas as pd
from datetime import datetime
import pytz
from typing import Dict, List, Any

# Configuration
TEXAS_TZ = pytz.timezone('America/Chicago')
OUTPUT_DIR = '../30_outputs/'

# Machine power ratings (estimated kW)
MACHINE_POWER_RATINGS = {
    '50 Ton': 75,
    'Variant 4000': 120,
    'Variant 6000': 180,
    'RP1225': 90,
    '1225-1': 90,
    'default': 100
}

def load_timerlogs(filepath: str) -> List[Dict]:
    """Load timerlogs from BSON dump JSON"""
    try:
        with open(filepath, 'r') as f:
            timerlogs = []
            for line in f:
                if line.strip():
                    timerlogs.append(json.loads(line))
        return timerlogs
    except FileNotFoundError:
        print(f"File not found: {filepath}")
        print("Run: bsondump ../../../dump/apms-today/timerlogs.bson > timerlogs_raw.json")
        return []

def load_machines(filepath: str) -> Dict[str, Dict]:
    """Load machine information and create lookup dictionary"""
    try:
        with open(filepath, 'r') as f:
            machines = {}
            for line in f:
                if line.strip():
                    machine = json.loads(line)
                    machines[machine['_id']['$oid']] = machine
        return machines
    except FileNotFoundError:
        print(f"File not found: {filepath}")
        print("Run: bsondump ../../../dump/apms-today/machines.bson > machines_raw.json")
        return {}

def normalize_timestamp(timestamp_obj: Dict) -> str:
    """Convert MongoDB timestamp to ISO 8601 string"""
    if isinstance(timestamp_obj, dict) and '$date' in timestamp_obj:
        if '$numberLong' in timestamp_obj['$date']:
            epoch_ms = int(timestamp_obj['$date']['$numberLong'])
        else:
            epoch_ms = int(timestamp_obj['$date'])
        
        # Convert to datetime and localize to Texas timezone
        dt = datetime.fromtimestamp(epoch_ms / 1000, tz=pytz.UTC)
        dt_texas = dt.astimezone(TEXAS_TZ)
        return dt_texas.isoformat()
    return None

def normalize_production_data(timerlogs: List[Dict], machines: Dict[str, Dict]) -> pd.DataFrame:
    """Normalize production data from timerlogs"""
    normalized_data = []
    
    for log in timerlogs:
        # Skip logs without production details
        if 'details' not in log or 'tons' not in log.get('details', {}):
            continue
            
        # Get machine information
        machine_id = log.get('machineId', '')
        if isinstance(machine_id, dict):
            machine_id = machine_id.get('$oid', '')
        machine_info = machines.get(machine_id, {})
        machine_name = machine_info.get('name', 'Unknown')
        
        # Estimate machine power
        machine_power_kw = MACHINE_POWER_RATINGS.get(machine_name, MACHINE_POWER_RATINGS['default'])
        
        # Calculate runtime in hours
        started_at = normalize_timestamp(log.get('startedAt'))
        ended_at = normalize_timestamp(log.get('endedAt'))
        
        runtime_hours = 0
        if started_at and ended_at:
            start_dt = datetime.fromisoformat(started_at)
            end_dt = datetime.fromisoformat(ended_at)
            runtime_hours = (end_dt - start_dt).total_seconds() / 3600
        
        # Extract production metrics
        # Handle stop_reason - could be string, list, or None
        stop_reason_raw = log.get('stopReason')
        if isinstance(stop_reason_raw, list):
            stop_reason = ', '.join(stop_reason_raw)
        elif isinstance(stop_reason_raw, str):
            stop_reason = stop_reason_raw
        else:
            stop_reason = ''
        
        details = log.get('details', {})
        normalized_record = {
            'timestamp': started_at,
            'machine_id': machine_id,
            'machine_name': machine_name,
            'machine_class': machine_info.get('machineClassId', {}).get('$oid', ''),
            'location_id': log.get('locationId', {}).get('$oid', ''),
            'job_id': log.get('jobId', {}).get('$oid', ''),
            'operator_name': log.get('operatorName', ''),
            'cycle_number': log.get('cycle', 0),
            'global_cycle': log.get('globalCycle', 0),
            
            # Production metrics
            'tons_produced': details.get('tons', 0),
            'cycle_time_seconds': log.get('time', 0),
            'target_rate_per_hour': details.get('targetRate', 0),
            'run_rate_type': details.get('runRate', ''),
            'production_status': log.get('status', ''),
            'stop_reason': stop_reason,
            
            # Calculated fields
            'runtime_hours': runtime_hours,
            'machine_power_kw': machine_power_kw,
            'estimated_energy_kwh': runtime_hours * machine_power_kw,
            
            # Efficiency calculations
            'actual_rate_tons_per_hour': details.get('tons', 0) / max(runtime_hours, 0.001),
            'efficiency_ratio': (details.get('tons', 0) / max(runtime_hours, 0.001)) / max(details.get('targetRate', 1), 1)
        }
        
        normalized_data.append(normalized_record)
    
    return pd.DataFrame(normalized_data)

def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Apply data validation rules"""
    initial_count = len(df)
    
    # Filter out invalid production data
    df = df[
        (df['tons_produced'] > 0.001) & 
        (df['tons_produced'] < 100) &
        (df['cycle_time_seconds'] > 0) &
        (df['cycle_time_seconds'] < 86400)
    ]
    
    print(f"Data validation: {initial_count} -> {len(df)} records ({len(df)/initial_count*100:.1f}% valid)")
    
    return df

def main():
    """Main normalization process"""
    print("Starting production data normalization...")
    
    # Load raw data
    timerlogs = load_timerlogs('timerlogs_raw.json')
    machines = load_machines('machines_raw.json')
    
    if not timerlogs:
        print("No timerlogs data available. Please extract BSON data first.")
        return
    
    print(f"Loaded {len(timerlogs)} timerlogs, {len(machines)} machines")
    
    # Normalize data
    df_normalized = normalize_production_data(timerlogs, machines)
    print(f"Normalized {len(df_normalized)} production records")
    
    # Validate data
    df_validated = validate_data(df_normalized)
    
    # Save normalized data
    output_file = f'{OUTPUT_DIR}/normalized_production_data.csv'
    df_validated.to_csv(output_file, index=False)
    print(f"Saved normalized data to: {output_file}")
    
    # Generate summary stats
    summary = {
        'total_records': len(df_validated),
        'date_range': {
            'start': df_validated['timestamp'].min(),
            'end': df_validated['timestamp'].max()
        },
        'total_tons_produced': df_validated['tons_produced'].sum(),
        'total_estimated_energy_kwh': df_validated['estimated_energy_kwh'].sum(),
        'unique_machines': df_validated['machine_name'].nunique(),
        'avg_efficiency_ratio': df_validated['efficiency_ratio'].mean()
    }
    
    with open(f'{OUTPUT_DIR}/normalization_summary.json', 'w') as f:
        json.dump(summary, f, indent=2, default=str)
    
    print("Normalization complete!")
    print(f"Summary: {summary}")

if __name__ == "__main__":
    main()