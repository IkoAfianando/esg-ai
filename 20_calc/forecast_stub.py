#!/usr/bin/env python3
"""
Basic Forecasting for ESG Metrics - Ameritex Pipe
Simple trend analysis and projection for sustainability planning
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class ESGForecaster:
    """Basic forecasting for ESG metrics and trends"""
    
    def __init__(self):
        self.models = {}
        self.predictions = {}
        
    def prepare_time_series_data(self, df: pd.DataFrame, metric_column: str, date_column: str = 'timestamp') -> pd.DataFrame:
        """Prepare data for time series analysis"""
        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Aggregate by day
        daily_data = df.groupby(df[date_column].dt.date).agg({
            metric_column: 'mean',
            'tons_produced': 'sum',
            'total_co2_kg': 'sum' if 'total_co2_kg' in df.columns else 'mean'
        }).reset_index()
        
        daily_data.columns = ['date', 'metric_value', 'daily_tons', 'daily_co2']
        daily_data['date'] = pd.to_datetime(daily_data['date'])
        daily_data = daily_data.sort_values('date')
        
        # Create time-based features
        daily_data['day_number'] = (daily_data['date'] - daily_data['date'].min()).dt.days
        daily_data['week_number'] = daily_data['date'].dt.isocalendar().week
        daily_data['day_of_week'] = daily_data['date'].dt.dayofweek
        
        return daily_data
    
    def linear_trend_forecast(self, daily_data: pd.DataFrame, days_ahead: int = 30) -> Dict:
        """Simple linear trend forecasting"""
        if len(daily_data) < 3:
            return {'error': 'Insufficient data for forecasting'}
        
        # Prepare features (X) and target (y)
        X = daily_data[['day_number']].values
        y = daily_data['metric_value'].values
        
        # Fit linear regression model
        model = LinearRegression()
        model.fit(X, y)
        
        # Generate predictions for existing data
        y_pred = model.predict(X)
        
        # Calculate model performance
        mae = mean_absolute_error(y, y_pred)
        r2 = r2_score(y, y_pred)
        
        # Generate future predictions
        last_day = daily_data['day_number'].max()
        future_days = np.arange(last_day + 1, last_day + days_ahead + 1).reshape(-1, 1)
        future_predictions = model.predict(future_days)
        
        # Generate future dates
        last_date = daily_data['date'].max()
        future_dates = [last_date + timedelta(days=i) for i in range(1, days_ahead + 1)]
        
        return {
            'model_performance': {
                'r2_score': r2,
                'mean_absolute_error': mae,
                'trend_slope': model.coef_[0],
                'trend_direction': 'increasing' if model.coef_[0] > 0 else 'decreasing'
            },
            'historical_fit': {
                'dates': daily_data['date'].dt.strftime('%Y-%m-%d').tolist(),
                'actual_values': y.tolist(),
                'predicted_values': y_pred.tolist()
            },
            'future_forecast': {
                'dates': [d.strftime('%Y-%m-%d') for d in future_dates],
                'predicted_values': future_predictions.tolist(),
                'confidence_interval': self._calculate_confidence_interval(future_predictions, mae)
            }
        }
    
    def _calculate_confidence_interval(self, predictions: np.ndarray, mae: float, confidence: float = 0.95) -> Dict:
        """Calculate simple confidence intervals based on MAE"""
        margin = mae * 1.96  # Approximate 95% confidence interval
        
        return {
            'lower_bound': (predictions - margin).tolist(),
            'upper_bound': (predictions + margin).tolist(),
            'confidence_level': confidence
        }
    
    def forecast_co2_emissions(self, df: pd.DataFrame, days_ahead: int = 30) -> Dict:
        """Forecast CO2 emissions per ton"""
        if 'co2_kg_per_ton' not in df.columns:
            return {'error': 'CO2 data not available'}
        
        daily_data = self.prepare_time_series_data(df, 'co2_kg_per_ton')
        return self.linear_trend_forecast(daily_data, days_ahead)
    
    def forecast_energy_intensity(self, df: pd.DataFrame, days_ahead: int = 30) -> Dict:
        """Forecast energy consumption per ton"""
        if 'energy_kwh_per_ton' not in df.columns:
            return {'error': 'Energy data not available'}
        
        daily_data = self.prepare_time_series_data(df, 'energy_kwh_per_ton')
        return self.linear_trend_forecast(daily_data, days_ahead)
    
    def forecast_production_efficiency(self, df: pd.DataFrame, days_ahead: int = 30) -> Dict:
        """Forecast production efficiency"""
        if 'production_efficiency_pct' not in df.columns:
            return {'error': 'Efficiency data not available'}
        
        daily_data = self.prepare_time_series_data(df, 'production_efficiency_pct')
        return self.linear_trend_forecast(daily_data, days_ahead)
    
    def calculate_reduction_scenarios(self, df: pd.DataFrame) -> Dict:
        """Calculate CO2 reduction scenarios"""
        if 'co2_kg_per_ton' not in df.columns or 'energy_kwh_per_ton' not in df.columns:
            return {'error': 'Insufficient data for scenario analysis'}
        
        current_co2 = df['co2_kg_per_ton'].mean()
        current_energy = df['energy_kwh_per_ton'].mean()
        current_production = df['tons_produced'].sum()
        
        scenarios = {
            'baseline': {
                'description': 'Current performance maintained',
                'co2_kg_per_ton': current_co2,
                'energy_kwh_per_ton': current_energy,
                'annual_co2_reduction_pct': 0,
                'annual_energy_reduction_pct': 0
            },
            'efficiency_improvement_5pct': {
                'description': '5% efficiency improvement across all processes',
                'co2_kg_per_ton': current_co2 * 0.95,
                'energy_kwh_per_ton': current_energy * 0.95,
                'annual_co2_reduction_pct': 5,
                'annual_energy_reduction_pct': 5
            },
            'efficiency_improvement_10pct': {
                'description': '10% efficiency improvement through optimization',
                'co2_kg_per_ton': current_co2 * 0.90,
                'energy_kwh_per_ton': current_energy * 0.90,
                'annual_co2_reduction_pct': 10,
                'annual_energy_reduction_pct': 10
            },
            'renewable_energy_50pct': {
                'description': '50% renewable energy adoption',
                'co2_kg_per_ton': current_co2 * 0.7,  # Assuming 60% of CO2 from electricity
                'energy_kwh_per_ton': current_energy,  # Same energy usage
                'annual_co2_reduction_pct': 30,
                'annual_energy_reduction_pct': 0
            },
            'combined_optimization': {
                'description': '10% efficiency + 50% renewable energy',
                'co2_kg_per_ton': current_co2 * 0.90 * 0.7,
                'energy_kwh_per_ton': current_energy * 0.90,
                'annual_co2_reduction_pct': 37,
                'annual_energy_reduction_pct': 10
            }
        }
        
        # Calculate annual impact for each scenario
        for scenario_name, scenario in scenarios.items():
            annual_production = current_production * 365 / len(df)  # Extrapolate to annual
            scenario['annual_co2_tons'] = (scenario['co2_kg_per_ton'] * annual_production) / 1000
            scenario['annual_energy_mwh'] = (scenario['energy_kwh_per_ton'] * annual_production) / 1000
            
            if scenario_name != 'baseline':
                baseline_co2 = scenarios['baseline']['annual_co2_tons']
                baseline_energy = scenarios['baseline']['annual_energy_mwh']
                scenario['co2_savings_tons'] = baseline_co2 - scenario['annual_co2_tons']
                scenario['energy_savings_mwh'] = baseline_energy - scenario['annual_energy_mwh']
        
        return scenarios
    
    def generate_sustainability_targets(self, df: pd.DataFrame) -> Dict:
        """Generate sustainability improvement targets"""
        current_metrics = {
            'co2_kg_per_ton': df['co2_kg_per_ton'].mean() if 'co2_kg_per_ton' in df.columns else 0,
            'energy_kwh_per_ton': df['energy_kwh_per_ton'].mean() if 'energy_kwh_per_ton' in df.columns else 0,
            'efficiency_pct': df['production_efficiency_pct'].mean() if 'production_efficiency_pct' in df.columns else 0
        }
        
        # Industry benchmarks for pipe manufacturing
        industry_benchmarks = {
            'co2_kg_per_ton': 8.0,    # Industry average for steel pipe manufacturing
            'energy_kwh_per_ton': 25.0,  # Industry average energy intensity
            'efficiency_pct': 85.0       # Target production efficiency
        }
        
        targets = {}
        for metric, current_value in current_metrics.items():
            if current_value > 0:
                benchmark = industry_benchmarks[metric]
                
                # Calculate improvement potential
                if metric in ['co2_kg_per_ton', 'energy_kwh_per_ton']:
                    # Lower is better
                    improvement_potential = max(0, current_value - benchmark)
                    target_1_year = current_value - (improvement_potential * 0.3)  # 30% of gap in 1 year
                    target_3_year = current_value - (improvement_potential * 0.7)  # 70% of gap in 3 years
                else:
                    # Higher is better (efficiency)
                    improvement_potential = max(0, benchmark - current_value)
                    target_1_year = current_value + (improvement_potential * 0.3)
                    target_3_year = current_value + (improvement_potential * 0.7)
                
                targets[metric] = {
                    'current_value': current_value,
                    'industry_benchmark': benchmark,
                    'improvement_potential': improvement_potential,
                    'target_1_year': target_1_year,
                    'target_3_year': target_3_year,
                    'gap_to_benchmark': abs(current_value - benchmark)
                }
        
        return targets
    
    def generate_forecast_report(self, input_file: str) -> Dict:
        """Generate comprehensive forecast report"""
        print("🔮 Starting ESG forecasting analysis...")
        
        try:
            df = pd.read_csv(input_file)
            print(f"Loaded {len(df)} records for forecasting")
        except FileNotFoundError:
            print(f"❌ Input file not found: {input_file}")
            return {}
        
        if len(df) == 0:
            return {}
        
        # Generate forecasts
        co2_forecast = self.forecast_co2_emissions(df, 30)
        energy_forecast = self.forecast_energy_intensity(df, 30)
        efficiency_forecast = self.forecast_production_efficiency(df, 30)
        reduction_scenarios = self.calculate_reduction_scenarios(df)
        sustainability_targets = self.generate_sustainability_targets(df)
        
        report = {
            'forecast_metadata': {
                'generated_at': datetime.now().isoformat(),
                'forecast_horizon_days': 30,
                'base_data_records': len(df),
                'data_period': {
                    'start': df['timestamp'].min() if 'timestamp' in df.columns else 'Unknown',
                    'end': df['timestamp'].max() if 'timestamp' in df.columns else 'Unknown'
                }
            },
            'co2_forecast': co2_forecast,
            'energy_forecast': energy_forecast,
            'efficiency_forecast': efficiency_forecast,
            'reduction_scenarios': reduction_scenarios,
            'sustainability_targets': sustainability_targets,
            'recommendations': self._generate_forecast_recommendations(co2_forecast, energy_forecast, efficiency_forecast)
        }
        
        return report
    
    def _generate_forecast_recommendations(self, co2_forecast: Dict, energy_forecast: Dict, efficiency_forecast: Dict) -> List[str]:
        """Generate recommendations based on forecast results"""
        recommendations = []
        
        # CO2 trend analysis
        if 'model_performance' in co2_forecast:
            co2_trend = co2_forecast['model_performance']['trend_direction']
            if co2_trend == 'increasing':
                recommendations.append("CO2 intensity is trending upward. Implement immediate efficiency measures.")
        
        # Energy trend analysis  
        if 'model_performance' in energy_forecast:
            energy_trend = energy_forecast['model_performance']['trend_direction']
            if energy_trend == 'increasing':
                recommendations.append("Energy intensity is increasing. Review equipment efficiency and maintenance schedules.")
        
        # Efficiency trend analysis
        if 'model_performance' in efficiency_forecast:
            efficiency_trend = efficiency_forecast['model_performance']['trend_direction']
            if efficiency_trend == 'decreasing':
                recommendations.append("Production efficiency is declining. Investigate process bottlenecks and operator training needs.")
        
        # Model quality warnings
        if 'model_performance' in co2_forecast and co2_forecast['model_performance']['r2_score'] < 0.5:
            recommendations.append("CO2 forecast has low confidence. Increase data collection frequency for better predictions.")
        
        return recommendations

def main():
    """Main forecasting process"""
    print("🔮 Ameritex Pipe - ESG Forecasting Analysis")
    print("="*60)
    
    # Initialize forecaster
    forecaster = ESGForecaster()
    
    # Generate forecast report
    report = forecaster.generate_forecast_report('../30_outputs/co2_detailed_results.csv')
    
    if not report:
        print("❌ Unable to generate forecast report")
        return
    
    # Save forecast report
    output_file = '../30_outputs/esg_forecast_report.json'
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    print(f"💾 Saved forecast report to: {output_file}")
    
    # Print key forecast insights
    if 'co2_forecast' in report and 'model_performance' in report['co2_forecast']:
        co2_trend = report['co2_forecast']['model_performance']['trend_direction']
        print(f"📈 CO2 Intensity Trend: {co2_trend}")
    
    if 'reduction_scenarios' in report:
        print(f"\n🎯 REDUCTION SCENARIOS:")
        for scenario, details in report['reduction_scenarios'].items():
            if scenario != 'baseline':
                print(f"   {scenario}: {details['annual_co2_reduction_pct']:.0f}% CO2 reduction")
    
    if 'sustainability_targets' in report:
        print(f"\n🎯 SUSTAINABILITY TARGETS:")
        for metric, targets in report['sustainability_targets'].items():
            print(f"   {metric}: Current {targets['current_value']:.1f} → Target {targets['target_1_year']:.1f} (1yr)")
    
    if report.get('recommendations'):
        print(f"\n💡 FORECAST RECOMMENDATIONS:")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"   {i}. {rec}")
    
    print("\n✅ ESG forecasting complete!")

if __name__ == "__main__":
    main()