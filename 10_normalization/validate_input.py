#!/usr/bin/env python3
"""
Data Quality Validation for APMS ESG Analysis
Validates raw APMS data before processing
"""

import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Tuple

class APMSDataValidator:
    """Validates APMS data quality and completeness"""
    
    def __init__(self):
        self.validation_errors = []
        self.validation_warnings = []
        
    def validate_timerlogs(self, timerlogs: List[Dict]) -> Dict[str, Any]:
        """Validate timerlogs collection"""
        print("🔍 Validating timerlogs data...")
        
        validation_results = {
            'total_records': len(timerlogs),
            'valid_production_records': 0,
            'errors': [],
            'warnings': []
        }
        
        for i, log in enumerate(timerlogs):
            record_id = f"Record {i+1}"
            
            # Check required fields
            required_fields = ['_id', 'machineId', 'status', 'createdAt']
            missing_fields = [field for field in required_fields if field not in log]
            if missing_fields:
                validation_results['errors'].append(f"{record_id}: Missing fields: {missing_fields}")
                continue
            
            # Validate production data
            if 'details' in log and 'tons' in log['details']:
                validation_results['valid_production_records'] += 1
                
                tons = log['details']['tons']
                if tons <= 0:
                    validation_results['errors'].append(f"{record_id}: Invalid tons value: {tons}")
                elif tons > 100:
                    validation_results['warnings'].append(f"{record_id}: Very high tons value: {tons}")
            
            # Validate cycle time
            if 'time' in log:
                cycle_time = log['time']
                if cycle_time <= 0:
                    validation_results['errors'].append(f"{record_id}: Invalid cycle time: {cycle_time}")
                elif cycle_time > 86400:  # > 24 hours
                    validation_results['warnings'].append(f"{record_id}: Very long cycle time: {cycle_time}s")
            
            # Validate status values
            valid_statuses = ['Gain', 'Loss', 'New Session', 'End Production', 'Disabled Auto Start']
            if log.get('status') not in valid_statuses:
                validation_results['warnings'].append(f"{record_id}: Unknown status: {log.get('status')}")
            
            # Validate timestamps
            if 'startedAt' in log and 'endedAt' in log:
                try:
                    start_ts = self._extract_timestamp(log['startedAt'])
                    end_ts = self._extract_timestamp(log['endedAt'])
                    if start_ts and end_ts and end_ts < start_ts:
                        validation_results['errors'].append(f"{record_id}: End time before start time")
                except:
                    validation_results['warnings'].append(f"{record_id}: Timestamp parsing issue")
        
        return validation_results
    
    def validate_machines(self, machines: List[Dict]) -> Dict[str, Any]:
        """Validate machines collection"""
        print("🔧 Validating machines data...")
        
        validation_results = {
            'total_machines': len(machines),
            'machines_with_names': 0,
            'machines_with_location': 0,
            'errors': [],
            'warnings': []
        }
        
        machine_names = []
        for i, machine in enumerate(machines):
            machine_id = f"Machine {i+1}"
            
            # Check required fields
            if '_id' not in machine:
                validation_results['errors'].append(f"{machine_id}: Missing _id field")
                continue
            
            # Check name
            if 'name' in machine and machine['name']:
                validation_results['machines_with_names'] += 1
                machine_names.append(machine['name'])
            else:
                validation_results['warnings'].append(f"{machine_id}: Missing machine name")
            
            # Check location
            if 'locationId' in machine:
                validation_results['machines_with_location'] += 1
            else:
                validation_results['warnings'].append(f"{machine_id}: Missing location ID")
        
        # Check for duplicate machine names
        if len(machine_names) != len(set(machine_names)):
            validation_results['warnings'].append("Duplicate machine names found")
        
        return validation_results
    
    def validate_parts(self, parts: List[Dict]) -> Dict[str, Any]:
        """Validate parts collection"""
        print("📦 Validating parts data...")
        
        validation_results = {
            'total_parts': len(parts),
            'parts_with_weights': 0,
            'parts_with_target_rates': 0,
            'errors': [],
            'warnings': []
        }
        
        for i, part in enumerate(parts):
            part_id = f"Part {i+1}"
            
            # Check weight data
            if 'finishGoodWeightTons' in part or 'finishGoodWeightPounds' in part:
                validation_results['parts_with_weights'] += 1
                
                # Validate weight values
                if 'finishGoodWeightTons' in part:
                    tons = part['finishGoodWeightTons']
                    if isinstance(tons, dict) and '$numberDouble' in tons:
                        tons = float(tons['$numberDouble'])
                    if tons and tons > 100:
                        validation_results['warnings'].append(f"{part_id}: Very high weight: {tons} tons")
            
            # Check target rate
            if 'targetRate' in part:
                validation_results['parts_with_target_rates'] += 1
            
            # Check scrap tracking
            actual_weight = part.get('cageWeightActual')
            scrap_weight = part.get('cageWeightScrap')
            if actual_weight is None or scrap_weight is None:
                validation_results['warnings'].append(f"{part_id}: Missing scrap/actual weight data")
        
        return validation_results
    
    def _extract_timestamp(self, timestamp_obj: Dict) -> int:
        """Extract timestamp from MongoDB format"""
        if isinstance(timestamp_obj, dict) and '$date' in timestamp_obj:
            if '$numberLong' in timestamp_obj['$date']:
                return int(timestamp_obj['$date']['$numberLong'])
            else:
                return int(timestamp_obj['$date'])
        return None
    
    def generate_validation_report(self, timerlogs: List[Dict], machines: List[Dict], parts: List[Dict]) -> Dict:
        """Generate comprehensive validation report"""
        print("📊 Generating validation report...")
        
        # Run validations
        timerlogs_result = self.validate_timerlogs(timerlogs)
        machines_result = self.validate_machines(machines)
        parts_result = self.validate_parts(parts)
        
        # Overall assessment
        total_errors = len(timerlogs_result['errors']) + len(machines_result['errors']) + len(parts_result['errors'])
        total_warnings = len(timerlogs_result['warnings']) + len(machines_result['warnings']) + len(parts_result['warnings'])
        
        overall_quality = "HIGH"
        if total_errors > 5:
            overall_quality = "LOW"
        elif total_errors > 0 or total_warnings > 10:
            overall_quality = "MEDIUM"
        
        report = {
            'validation_timestamp': datetime.now().isoformat(),
            'overall_quality': overall_quality,
            'summary': {
                'total_errors': total_errors,
                'total_warnings': total_warnings,
                'timerlogs_count': timerlogs_result['total_records'],
                'valid_production_records': timerlogs_result['valid_production_records'],
                'machines_count': machines_result['total_machines'],
                'parts_count': parts_result['total_parts']
            },
            'details': {
                'timerlogs': timerlogs_result,
                'machines': machines_result,
                'parts': parts_result
            },
            'esg_readiness': {
                'production_data_available': timerlogs_result['valid_production_records'] > 0,
                'machine_classification_available': machines_result['machines_with_names'] > 0,
                'material_tracking_available': parts_result['parts_with_weights'] > 0,
                'energy_estimation_possible': machines_result['machines_with_names'] > 0,
                'co2_calculation_ready': timerlogs_result['valid_production_records'] > 0 and machines_result['machines_with_names'] > 0
            },
            'recommendations': []
        }
        
        # Add recommendations based on findings
        if total_errors > 0:
            report['recommendations'].append("Fix data errors before processing")
        if timerlogs_result['valid_production_records'] == 0:
            report['recommendations'].append("No production data available - check timerlogs extraction")
        if machines_result['machines_with_names'] < machines_result['total_machines']:
            report['recommendations'].append("Some machines missing names - affects energy estimation")
        if parts_result['parts_with_weights'] == 0:
            report['recommendations'].append("No weight data in parts - limits material efficiency analysis")
        
        return report

def load_json_lines(filepath: str) -> List[Dict]:
    """Load BSON dump JSON lines format"""
    try:
        with open(filepath, 'r') as f:
            data = []
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        return data
    except FileNotFoundError:
        print(f"⚠️  File not found: {filepath}")
        return []

def main():
    """Main validation process"""
    print("🚀 Starting APMS data validation...")
    
    # Load data files
    timerlogs = load_json_lines('timerlogs_raw.json')
    machines = load_json_lines('machines_raw.json') 
    parts = load_json_lines('parts_raw.json')
    
    if not any([timerlogs, machines, parts]):
        print("❌ No data files found. Please extract BSON data first:")
        print("   bsondump ../../../dump/apms-today/timerlogs.bson > timerlogs_raw.json")
        print("   bsondump ../../../dump/apms-today/machines.bson > machines_raw.json")
        print("   bsondump ../../../dump/apms-today/parts.bson > parts_raw.json")
        return
    
    # Run validation
    validator = APMSDataValidator()
    report = validator.generate_validation_report(timerlogs, machines, parts)
    
    # Save validation report
    with open('../30_outputs/data_validation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print summary
    print("\n" + "="*60)
    print("📋 VALIDATION SUMMARY")
    print("="*60)
    print(f"Overall Quality: {report['overall_quality']}")
    print(f"Total Errors: {report['summary']['total_errors']}")
    print(f"Total Warnings: {report['summary']['total_warnings']}")
    print(f"Production Records: {report['summary']['valid_production_records']}")
    print(f"ESG Calculation Ready: {'✅' if report['esg_readiness']['co2_calculation_ready'] else '❌'}")
    
    if report['recommendations']:
        print("\n🎯 RECOMMENDATIONS:")
        for rec in report['recommendations']:
            print(f"   • {rec}")
    
    print(f"\n📄 Detailed report saved to: ../30_outputs/data_validation_report.json")

if __name__ == "__main__":
    main()