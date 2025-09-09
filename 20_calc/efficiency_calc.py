#!/usr/bin/env python3
"""
Production Efficiency Analysis for Ameritex Pipe Manufacturing
Calculates operational efficiency metrics from APMS data
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List

class EfficiencyCalculator:
    """Calculate various efficiency metrics for manufacturing operations"""
    
    def __init__(self):
        self.metrics = {}
        
    def calculate_machine_utilization(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate machine utilization rates"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Group by machine and day to calculate utilization
        daily_utilization = []
        
        for machine_name in df['machine_name'].unique():
            machine_data = df[df['machine_name'] == machine_name].copy()
            machine_data = machine_data.sort_values('timestamp')
            
            # Group by date
            machine_data['date'] = machine_data['timestamp'].dt.date
            
            for date in machine_data['date'].unique():
                day_data = machine_data[machine_data['date'] == date]
                
                # Calculate active time vs total time
                total_runtime_hours = day_data['runtime_hours'].sum()
                available_hours = 24  # Assuming 24/7 operation potential
                
                # Count different activity types
                gain_cycles = len(day_data[day_data['production_status'] == 'Gain'])
                loss_cycles = len(day_data[day_data['production_status'] == 'Loss'])
                total_cycles = len(day_data)
                
                utilization_record = {
                    'date': date,
                    'machine_name': machine_name,
                    'total_runtime_hours': total_runtime_hours,
                    'available_hours': available_hours,
                    'utilization_pct': min((total_runtime_hours / available_hours) * 100, 100),
                    'gain_cycles': gain_cycles,
                    'loss_cycles': loss_cycles,
                    'total_cycles': total_cycles,
                    'gain_ratio_pct': (gain_cycles / max(total_cycles, 1)) * 100,
                    'total_production_tons': day_data['tons_produced'].sum()
                }
                daily_utilization.append(utilization_record)
        
        return pd.DataFrame(daily_utilization)
    
    def calculate_oee_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Overall Equipment Effectiveness (OEE)"""
        df = df.copy()
        
        # OEE = Availability × Performance × Quality
        
        # Availability: Actual runtime / Planned runtime
        df['availability_pct'] = np.where(
            df['cycle_time_seconds'] > 0,
            np.minimum(100, (df['runtime_hours'] * 3600 / df['cycle_time_seconds']) * 100),
            0
        )
        
        # Performance: Actual production rate / Target production rate  
        df['performance_pct'] = np.where(
            df['target_rate_per_hour'] > 0,
            np.minimum(100, (df['actual_rate_tons_per_hour'] / df['target_rate_per_hour']) * 100),
            0
        )
        
        # Quality: Assume 95% quality rate (no direct quality data available)
        # This would need actual quality/scrap data to be accurate
        df['quality_pct'] = 95.0  # Placeholder - should be calculated from actual scrap data
        
        # Calculate OEE
        df['oee_pct'] = (df['availability_pct'] * df['performance_pct'] * df['quality_pct']) / 10000
        
        return df
    
    def calculate_throughput_metrics(self, df: pd.DataFrame) -> Dict:
        """Calculate throughput and capacity metrics"""
        if len(df) == 0:
            return {}
        
        # Overall throughput
        total_tons = df['tons_produced'].sum()
        total_time_hours = df['runtime_hours'].sum()
        avg_throughput = total_tons / max(total_time_hours, 0.001)
        
        # By machine class
        machine_throughput = df.groupby('machine_name').agg({
            'tons_produced': 'sum',
            'runtime_hours': 'sum',
            'actual_rate_tons_per_hour': 'mean',
            'target_rate_per_hour': 'mean'
        }).reset_index()
        
        machine_throughput['actual_throughput'] = machine_throughput['tons_produced'] / machine_throughput['runtime_hours']
        machine_throughput['capacity_utilization_pct'] = (
            machine_throughput['actual_throughput'] / machine_throughput['target_rate_per_hour'] * 100
        )
        
        # Identify bottlenecks
        bottleneck_machines = machine_throughput[
            machine_throughput['capacity_utilization_pct'] > 90
        ].sort_values('capacity_utilization_pct', ascending=False)
        
        return {
            'overall_throughput_tons_per_hour': avg_throughput,
            'total_production_tons': total_tons,
            'total_runtime_hours': total_time_hours,
            'machine_throughput': machine_throughput.to_dict('records'),
            'bottleneck_machines': bottleneck_machines.to_dict('records')
        }
    
    def calculate_cycle_time_analysis(self, df: pd.DataFrame) -> Dict:
        """Analyze cycle time patterns and variations"""
        if len(df) == 0:
            return {}
        
        cycle_analysis = {
            'overall_stats': {
                'avg_cycle_time_seconds': df['cycle_time_seconds'].mean(),
                'min_cycle_time_seconds': df['cycle_time_seconds'].min(),
                'max_cycle_time_seconds': df['cycle_time_seconds'].max(),
                'std_cycle_time_seconds': df['cycle_time_seconds'].std(),
                'coefficient_of_variation': df['cycle_time_seconds'].std() / df['cycle_time_seconds'].mean()
            }
        }
        
        # Cycle time by machine
        machine_cycle_times = df.groupby('machine_name')['cycle_time_seconds'].agg([
            'mean', 'std', 'min', 'max', 'count'
        ]).reset_index()
        machine_cycle_times['cv'] = machine_cycle_times['std'] / machine_cycle_times['mean']
        
        cycle_analysis['by_machine'] = machine_cycle_times.to_dict('records')
        
        # Identify machines with high cycle time variability
        high_variability = machine_cycle_times[machine_cycle_times['cv'] > 0.3]
        cycle_analysis['high_variability_machines'] = high_variability.to_dict('records')
        
        return cycle_analysis
    
    def calculate_downtime_analysis(self, df: pd.DataFrame) -> Dict:
        """Analyze downtime patterns and reasons"""
        if len(df) == 0:
            return {}
        
        # Analyze stop reasons
        downtime_reasons = df[df['production_status'].isin(['Loss', 'End Production'])]
        
        reason_analysis = downtime_reasons.groupby('stop_reason').agg({
            'runtime_hours': 'sum',
            'cycle_time_seconds': 'mean'
        }).reset_index()
        reason_analysis = reason_analysis.sort_values('runtime_hours', ascending=False)
        
        # Calculate downtime by machine
        machine_downtime = df.groupby(['machine_name', 'production_status']).agg({
            'runtime_hours': 'sum',
            'cycle_time_seconds': 'count'
        }).reset_index()
        
        return {
            'total_downtime_reasons': len(downtime_reasons),
            'top_downtime_reasons': reason_analysis.head(10).to_dict('records'),
            'machine_downtime_breakdown': machine_downtime.to_dict('records')
        }
    
    def generate_efficiency_report(self, input_file: str) -> Dict:
        """Generate comprehensive efficiency report"""
        print("📊 Starting efficiency analysis...")
        
        # Load data
        try:
            df = pd.read_csv(input_file)
            print(f"Loaded {len(df)} records for efficiency analysis")
        except FileNotFoundError:
            print(f"❌ Input file not found: {input_file}")
            return {}
        
        if len(df) == 0:
            print("❌ No data available for analysis")
            return {}
        
        # Calculate various efficiency metrics
        df_oee = self.calculate_oee_metrics(df)
        df_utilization = self.calculate_machine_utilization(df)
        throughput_metrics = self.calculate_throughput_metrics(df)
        cycle_time_analysis = self.calculate_cycle_time_analysis(df)
        downtime_analysis = self.calculate_downtime_analysis(df)
        
        # Generate summary report
        report = {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'data_period': {
                    'start': df['timestamp'].min() if 'timestamp' in df.columns else 'Unknown',
                    'end': df['timestamp'].max() if 'timestamp' in df.columns else 'Unknown'
                },
                'total_records_analyzed': len(df),
                'unique_machines': df['machine_name'].nunique(),
                'total_production_tons': df['tons_produced'].sum()
            },
            'oee_summary': {
                'average_oee_pct': df_oee['oee_pct'].mean(),
                'best_performing_machine': df_oee.loc[df_oee['oee_pct'].idxmax(), 'machine_name'] if len(df_oee) > 0 else 'N/A',
                'worst_performing_machine': df_oee.loc[df_oee['oee_pct'].idxmin(), 'machine_name'] if len(df_oee) > 0 else 'N/A',
                'machines_above_80_oee': len(df_oee[df_oee['oee_pct'] > 80]),
                'average_availability_pct': df_oee['availability_pct'].mean(),
                'average_performance_pct': df_oee['performance_pct'].mean()
            },
            'utilization_summary': {
                'average_utilization_pct': df_utilization['utilization_pct'].mean() if len(df_utilization) > 0 else 0,
                'total_runtime_hours': df_utilization['total_runtime_hours'].sum() if len(df_utilization) > 0 else 0,
                'best_utilized_machine': df_utilization.loc[df_utilization['utilization_pct'].idxmax(), 'machine_name'] if len(df_utilization) > 0 else 'N/A',
                'average_gain_ratio_pct': df_utilization['gain_ratio_pct'].mean() if len(df_utilization) > 0 else 0
            },
            'throughput_analysis': throughput_metrics,
            'cycle_time_analysis': cycle_time_analysis,
            'downtime_analysis': downtime_analysis,
            'recommendations': []
        }
        
        # Generate recommendations
        avg_oee = report['oee_summary']['average_oee_pct']
        if avg_oee < 60:
            report['recommendations'].append("Critical: Overall OEE is below 60%. Focus on availability and performance improvements.")
        elif avg_oee < 75:
            report['recommendations'].append("Warning: OEE is below industry standard (75%). Investigate bottlenecks.")
        
        avg_util = report['utilization_summary']['average_utilization_pct']
        if avg_util < 70:
            report['recommendations'].append("Machine utilization is low. Consider optimizing scheduling or maintenance.")
        
        if cycle_time_analysis and cycle_time_analysis['overall_stats']['coefficient_of_variation'] > 0.3:
            report['recommendations'].append("High cycle time variability detected. Standardize processes.")
        
        return report
    
    def save_efficiency_report(self, report: Dict, output_file: str):
        """Save efficiency report to file"""
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Also create a markdown summary
        md_file = output_file.replace('.json', '.md')
        self.create_markdown_report(report, md_file)
    
    def create_markdown_report(self, report: Dict, output_file: str):
        """Create a markdown version of the efficiency report"""
        content = f"""# Ameritex Pipe - Production Efficiency Analysis Report

## 📋 Executive Summary
- **Report Period**: {report['report_metadata']['data_period']['start']} to {report['report_metadata']['data_period']['end']}
- **Total Production**: {report['report_metadata']['total_production_tons']:.1f} tons
- **Machines Analyzed**: {report['report_metadata']['unique_machines']} machines
- **Records Processed**: {report['report_metadata']['total_records_analyzed']} production cycles

## 🎯 Key Performance Indicators

### Overall Equipment Effectiveness (OEE)
- **Average OEE**: {report['oee_summary']['average_oee_pct']:.1f}%
- **Best Performing Machine**: {report['oee_summary']['best_performing_machine']}
- **Machines Above 80% OEE**: {report['oee_summary']['machines_above_80_oee']}
- **Average Availability**: {report['oee_summary']['average_availability_pct']:.1f}%
- **Average Performance**: {report['oee_summary']['average_performance_pct']:.1f}%

### Machine Utilization
- **Average Utilization**: {report['utilization_summary']['average_utilization_pct']:.1f}%
- **Total Runtime**: {report['utilization_summary']['total_runtime_hours']:.1f} hours
- **Best Utilized Machine**: {report['utilization_summary']['best_utilized_machine']}
- **Average Gain Ratio**: {report['utilization_summary']['average_gain_ratio_pct']:.1f}%

### Throughput Analysis
- **Overall Throughput**: {report['throughput_analysis'].get('overall_throughput_tons_per_hour', 0):.2f} tons/hour
- **Total Production**: {report['throughput_analysis'].get('total_production_tons', 0):.1f} tons
- **Total Runtime**: {report['throughput_analysis'].get('total_runtime_hours', 0):.1f} hours

## 📊 Detailed Analysis

### Cycle Time Performance
- **Average Cycle Time**: {report['cycle_time_analysis'].get('overall_stats', {}).get('avg_cycle_time_seconds', 0):.1f} seconds
- **Cycle Time Variability**: {report['cycle_time_analysis'].get('overall_stats', {}).get('coefficient_of_variation', 0):.3f}
- **Fastest Cycle**: {report['cycle_time_analysis'].get('overall_stats', {}).get('min_cycle_time_seconds', 0):.1f} seconds
- **Slowest Cycle**: {report['cycle_time_analysis'].get('overall_stats', {}).get('max_cycle_time_seconds', 0):.1f} seconds

### Machine Performance Breakdown
"""

        if 'machine_throughput' in report['throughput_analysis']:
            content += "\n| Machine | Production (tons) | Runtime (hrs) | Throughput (t/h) | Capacity Utilization |\n"
            content += "|---------|------------------|---------------|------------------|---------------------|\n"
            
            for machine in report['throughput_analysis']['machine_throughput']:
                content += f"| {machine['machine_name']} | {machine['tons_produced']:.1f} | {machine['runtime_hours']:.1f} | {machine['actual_throughput']:.2f} | {machine['capacity_utilization_pct']:.1f}% |\n"

        content += f"""

## 🚨 Recommendations

"""
        for i, rec in enumerate(report['recommendations'], 1):
            content += f"{i}. {rec}\n"

        content += f"""

## 📈 Performance Benchmarks

### Industry Standards (Pipe Manufacturing)
- **Target OEE**: 75-85%
- **Target Utilization**: 80-90%
- **Target Availability**: 90-95%
- **Target Performance**: 85-95%

### Current Performance vs Benchmarks
- **OEE Gap**: {75 - report['oee_summary']['average_oee_pct']:.1f} percentage points to industry minimum
- **Utilization Gap**: {80 - report['utilization_summary']['average_utilization_pct']:.1f} percentage points to target

---

*Generated on: {report['report_metadata']['generated_at']}*  
*Data Source: APMS Production System*
"""

        with open(output_file, 'w') as f:
            f.write(content)

def main():
    """Main efficiency calculation process"""
    print("📊 Ameritex Pipe - Production Efficiency Analysis")
    print("="*60)
    
    # Initialize calculator
    calculator = EfficiencyCalculator()
    
    # Generate efficiency report
    report = calculator.generate_efficiency_report('../30_outputs/normalized_production_data.csv')
    
    if not report:
        print("❌ Unable to generate efficiency report")
        return
    
    # Save reports
    json_file = '../30_outputs/efficiency_analysis.json'
    calculator.save_efficiency_report(report, json_file)
    print(f"💾 Saved efficiency analysis to: {json_file}")
    print(f"📄 Saved markdown report to: ../30_outputs/efficiency_analysis.md")
    
    # Print key metrics
    print(f"\n🎯 KEY EFFICIENCY METRICS:")
    print(f"   Average OEE: {report['oee_summary']['average_oee_pct']:.1f}%")
    print(f"   Machine Utilization: {report['utilization_summary']['average_utilization_pct']:.1f}%")
    print(f"   Production Throughput: {report['throughput_analysis'].get('overall_throughput_tons_per_hour', 0):.2f} tons/hour")
    print(f"   Best Machine: {report['oee_summary']['best_performing_machine']}")
    
    if report['recommendations']:
        print(f"\n💡 TOP RECOMMENDATIONS:")
        for i, rec in enumerate(report['recommendations'][:3], 1):
            print(f"   {i}. {rec}")
    
    print("\n✅ Efficiency analysis complete!")

if __name__ == "__main__":
    main()