#!/usr/bin/env python3
"""
CO2 Footprint Calculation for Ameritex Pipe Manufacturing
Calculates carbon emissions per ton of product using APMS production data
"""

import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Tuple
import numpy as np

# Emission Factors (kg CO2 per unit)
EMISSION_FACTORS = {
    'electricity': {
        'texas_grid': 0.4,  # kg CO2 per kWh (EPA eGRID Texas average)
        'ercot_average': 0.35,  # ERCOT grid average
        'renewable_mix': 0.15   # If using renewable energy
    },
    'natural_gas': {
        'combustion': 2.0,  # kg CO2 per m³ (IPCC factor)
        'heating_process': 1.8  # Industrial heating processes
    },
    'diesel': {
        'combustion': 2.68,  # kg CO2 per liter
        'mobile_equipment': 2.75  # Including equipment efficiency losses
    }
}

# Process-specific estimates for pipe manufacturing
PROCESS_ESTIMATES = {
    'heating_gas_per_ton': 0.05,  # m³ natural gas per ton of product
    'cooling_water_energy': 2.5,  # kWh per ton for cooling processes
    'material_handling_energy': 1.2,  # kWh per ton for material handling
    'quality_control_energy': 0.5   # kWh per ton for quality processes
}

# Machine-specific energy intensities (kWh per ton)
MACHINE_ENERGY_INTENSITY = {
    '50 Ton': 35.0,
    'Variant 4000': 28.5, 
    'Variant 6000': 32.0,
    'RP1225': 30.5,
    '1225-1': 30.5,
    'default': 30.0
}

class CO2Calculator:
    """Calculate CO2 emissions from production data"""
    
    def __init__(self, emission_scenario: str = 'texas_grid'):
        self.emission_scenario = emission_scenario
        self.electricity_factor = EMISSION_FACTORS['electricity'][emission_scenario]
        
    def calculate_energy_consumption(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate estimated energy consumption"""
        df = df.copy()
        
        # Method 1: Runtime-based calculation
        df['energy_runtime_kwh'] = df['runtime_hours'] * df['machine_power_kw']
        
        # Method 2: Production intensity-based calculation
        df['energy_intensity_kwh_per_ton'] = df['machine_name'].map(
            lambda x: MACHINE_ENERGY_INTENSITY.get(x, MACHINE_ENERGY_INTENSITY['default'])
        )
        df['energy_production_kwh'] = df['tons_produced'] * df['energy_intensity_kwh_per_ton']
        
        # Use production-based if available, otherwise runtime-based
        df['estimated_energy_kwh'] = np.where(
            df['tons_produced'] > 0,
            df['energy_production_kwh'],
            df['energy_runtime_kwh']
        )
        
        # Add process energy estimates
        df['heating_energy_kwh'] = df['tons_produced'] * PROCESS_ESTIMATES['heating_gas_per_ton'] * 10.5  # Convert gas to electric equivalent
        df['cooling_energy_kwh'] = df['tons_produced'] * PROCESS_ESTIMATES['cooling_water_energy']
        df['handling_energy_kwh'] = df['tons_produced'] * PROCESS_ESTIMATES['material_handling_energy']
        df['qc_energy_kwh'] = df['tons_produced'] * PROCESS_ESTIMATES['quality_control_energy']
        
        df['total_energy_kwh'] = (
            df['estimated_energy_kwh'] + 
            df['heating_energy_kwh'] + 
            df['cooling_energy_kwh'] + 
            df['handling_energy_kwh'] + 
            df['qc_energy_kwh']
        )
        
        return df
    
    def calculate_direct_emissions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Scope 1 emissions (direct fuel combustion)"""
        df = df.copy()
        
        # Natural gas for heating processes
        df['gas_consumption_m3'] = df['tons_produced'] * PROCESS_ESTIMATES['heating_gas_per_ton']
        df['scope1_emissions_kg'] = df['gas_consumption_m3'] * EMISSION_FACTORS['natural_gas']['heating_process']
        
        return df
    
    def calculate_indirect_emissions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Scope 2 emissions (purchased electricity)"""
        df = df.copy()
        
        df['scope2_emissions_kg'] = df['total_energy_kwh'] * self.electricity_factor
        
        return df
    
    def calculate_co2_per_ton(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate CO2 emissions per ton of product"""
        df = df.copy()
        
        # Total emissions
        df['total_co2_kg'] = df['scope1_emissions_kg'] + df['scope2_emissions_kg']
        
        # CO2 per ton (avoid division by zero)
        df['co2_kg_per_ton'] = np.where(
            df['tons_produced'] > 0,
            df['total_co2_kg'] / df['tons_produced'],
            0
        )
        
        # Energy intensity per ton
        df['energy_kwh_per_ton'] = np.where(
            df['tons_produced'] > 0,
            df['total_energy_kwh'] / df['tons_produced'],
            0
        )
        
        return df
    
    def calculate_efficiency_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate production and energy efficiency metrics"""
        df = df.copy()
        
        # Production efficiency vs target
        df['production_efficiency_pct'] = np.where(
            df['target_rate_per_hour'] > 0,
            (df['actual_rate_tons_per_hour'] / df['target_rate_per_hour']) * 100,
            0
        )
        
        # Energy efficiency (lower energy per ton is better)
        baseline_energy = 35.0  # kWh per ton baseline
        df['energy_efficiency_pct'] = np.where(
            df['energy_kwh_per_ton'] > 0,
            (baseline_energy / df['energy_kwh_per_ton']) * 100,
            0
        )
        
        # Overall sustainability score (weighted average)
        df['sustainability_score'] = (
            df['production_efficiency_pct'] * 0.4 +
            df['energy_efficiency_pct'] * 0.4 +
            100 * 0.2  # Base score for operational status
        ).round(1)
        
        return df
    
    def process_production_data(self, input_file: str) -> pd.DataFrame:
        """Complete CO2 calculation pipeline"""
        print("🏭 Starting CO2 footprint calculations...")
        
        # Load normalized production data
        try:
            df = pd.read_csv(input_file)
            print(f"Loaded {len(df)} production records")
        except FileNotFoundError:
            print(f"❌ Input file not found: {input_file}")
            print("Run normalize_production.py first")
            return pd.DataFrame()
        
        # Filter valid production records
        df_production = df[df['tons_produced'] > 0].copy()
        print(f"Processing {len(df_production)} valid production records")
        
        if len(df_production) == 0:
            print("❌ No valid production records found")
            return pd.DataFrame()
        
        # Calculate emissions
        df_result = self.calculate_energy_consumption(df_production)
        df_result = self.calculate_direct_emissions(df_result)
        df_result = self.calculate_indirect_emissions(df_result)
        df_result = self.calculate_co2_per_ton(df_result)
        df_result = self.calculate_efficiency_metrics(df_result)
        
        return df_result
    
    def generate_summary_stats(self, df: pd.DataFrame) -> Dict:
        """Generate summary statistics"""
        if len(df) == 0:
            return {}
        
        summary = {
            'reporting_period': {
                'start_date': df['timestamp'].min(),
                'end_date': df['timestamp'].max(),
                'total_records': len(df)
            },
            'production_summary': {
                'total_tons_produced': df['tons_produced'].sum(),
                'avg_tons_per_cycle': df['tons_produced'].mean(),
                'production_cycles': len(df)
            },
            'emissions_summary': {
                'total_co2_kg': df['total_co2_kg'].sum(),
                'avg_co2_kg_per_ton': df['co2_kg_per_ton'].mean(),
                'scope1_emissions_kg': df['scope1_emissions_kg'].sum(),
                'scope2_emissions_kg': df['scope2_emissions_kg'].sum()
            },
            'energy_summary': {
                'total_energy_kwh': df['total_energy_kwh'].sum(),
                'avg_energy_kwh_per_ton': df['energy_kwh_per_ton'].mean(),
                'energy_intensity_range': {
                    'min': df['energy_kwh_per_ton'].min(),
                    'max': df['energy_kwh_per_ton'].max()
                }
            },
            'efficiency_summary': {
                'avg_production_efficiency_pct': df['production_efficiency_pct'].mean(),
                'avg_energy_efficiency_pct': df['energy_efficiency_pct'].mean(),
                'avg_sustainability_score': df['sustainability_score'].mean()
            },
            'machine_performance': df.groupby('machine_name').agg({
                'tons_produced': 'sum',
                'co2_kg_per_ton': 'mean',
                'energy_kwh_per_ton': 'mean',
                'sustainability_score': 'mean'
            }).to_dict('index'),
            'calculation_parameters': {
                'emission_scenario': self.emission_scenario,
                'electricity_factor': self.electricity_factor,
                'process_estimates': PROCESS_ESTIMATES
            }
        }
        
        return summary

def main():
    """Main CO2 calculation process"""
    print("🌱 Ameritex Pipe - CO2 Footprint Calculation")
    print("="*60)
    
    # Initialize calculator
    calculator = CO2Calculator(emission_scenario='texas_grid')
    
    # Process production data
    df_result = calculator.process_production_data('../30_outputs/normalized_production_data.csv')
    
    if len(df_result) == 0:
        print("❌ No data to process")
        return
    
    # Save detailed results
    output_file = '../30_outputs/co2_detailed_results.csv'
    df_result.to_csv(output_file, index=False)
    print(f"💾 Saved detailed results to: {output_file}")
    
    # Generate CO2 per ton summary
    co2_summary = df_result.groupby(['timestamp', 'machine_name']).agg({
        'tons_produced': 'sum',
        'co2_kg_per_ton': 'mean',
        'total_co2_kg': 'sum',
        'energy_kwh_per_ton': 'mean'
    }).reset_index()
    
    co2_summary_file = '../30_outputs/CO2_per_ton.csv'
    co2_summary.to_csv(co2_summary_file, index=False)
    print(f"📊 Saved CO2 summary to: {co2_summary_file}")
    
    # Generate summary statistics
    summary_stats = calculator.generate_summary_stats(df_result)
    
    summary_file = '../30_outputs/co2_calculation_summary.json'
    with open(summary_file, 'w') as f:
        json.dump(summary_stats, f, indent=2, default=str)
    print(f"📈 Saved summary stats to: {summary_file}")
    
    # Print key results
    print("\n🎯 KEY RESULTS:")
    print(f"   Total Production: {summary_stats['production_summary']['total_tons_produced']:.1f} tons")
    print(f"   Total CO2 Emissions: {summary_stats['emissions_summary']['total_co2_kg']:.1f} kg")
    print(f"   Average CO2 Intensity: {summary_stats['emissions_summary']['avg_co2_kg_per_ton']:.1f} kg CO2/ton")
    print(f"   Average Energy Intensity: {summary_stats['energy_summary']['avg_energy_kwh_per_ton']:.1f} kWh/ton")
    print(f"   Average Sustainability Score: {summary_stats['efficiency_summary']['avg_sustainability_score']:.1f}/100")
    
    print("\n🏭 MACHINE PERFORMANCE:")
    for machine, stats in summary_stats['machine_performance'].items():
        print(f"   {machine}: {stats['co2_kg_per_ton']:.1f} kg CO2/ton, Score: {stats['sustainability_score']:.1f}")
    
    print("\n✅ CO2 calculation complete!")

if __name__ == "__main__":
    main()