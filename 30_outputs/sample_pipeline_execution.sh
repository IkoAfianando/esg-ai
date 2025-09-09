#!/bin/bash
# Sample ESG Pipeline Execution Script
# Run complete ESG analysis from raw APMS data to dashboard-ready outputs

echo "🌱 Ameritex Pipe - ESG Analysis Pipeline"
echo "======================================="

# Set working directory
cd "$(dirname "$0")/../"
echo "Working directory: $(pwd)"

# Step 1: Extract raw BSON data (if needed)
echo ""
echo "📂 Step 1: Extracting BSON data..."
if [ ! -f "10_normalization/timerlogs_raw.json" ]; then
    echo "Extracting timerlogs..."
    bsondump ../../../dump/apms-today/timerlogs.bson > 10_normalization/timerlogs_raw.json
fi

if [ ! -f "10_normalization/machines_raw.json" ]; then
    echo "Extracting machines..."
    bsondump ../../../dump/apms-today/machines.bson > 10_normalization/machines_raw.json
fi

if [ ! -f "10_normalization/parts_raw.json" ]; then
    echo "Extracting parts..."
    bsondump ../../../dump/apms-today/parts.bson > 10_normalization/parts_raw.json
fi

# Step 2: Data validation
echo ""
echo "🔍 Step 2: Data validation..."
cd 10_normalization
python3 validate_input.py
if [ $? -ne 0 ]; then
    echo "❌ Data validation failed. Check data quality before proceeding."
    exit 1
fi

# Step 3: Data normalization
echo ""
echo "🔄 Step 3: Data normalization..."
python3 normalize_production.py
if [ $? -ne 0 ]; then
    echo "❌ Data normalization failed."
    exit 1
fi

# Step 4: ESG calculations
echo ""
echo "🏭 Step 4: CO2 footprint calculation..."
cd ../20_calc
python3 co2_calc.py
if [ $? -ne 0 ]; then
    echo "❌ CO2 calculation failed."
    exit 1
fi

echo ""
echo "📊 Step 5: Efficiency analysis..."
python3 efficiency_calc.py
if [ $? -ne 0 ]; then
    echo "❌ Efficiency analysis failed."
    exit 1
fi

echo ""
echo "🔮 Step 6: Forecasting analysis..."
python3 forecast_stub.py
if [ $? -ne 0 ]; then
    echo "❌ Forecasting analysis failed."
    exit 1
fi

# Step 7: Summary report
echo ""
echo "📋 Step 7: Generating summary report..."
cd ../30_outputs
echo "Generated files:"
ls -la *.csv *.json *.md 2>/dev/null || echo "No output files found"

# Pipeline completion
echo ""
echo "✅ ESG Analysis Pipeline Complete!"
echo ""
echo "📊 Output Files Generated:"
echo "   • CO2_per_ton.csv - Carbon intensity by production cycle"
echo "   • Energy_Efficiency_Report.md - Operational efficiency analysis" 
echo "   • Sustainability_Metrics.json - Dashboard data feed"
echo "   • co2_detailed_results.csv - Detailed CO2 calculations"
echo "   • efficiency_analysis.json - Efficiency metrics"
echo "   • esg_forecast_report.json - Future projections"
echo ""
echo "🎯 Key Metrics Summary:"

# Extract key metrics if files exist
if [ -f "Sustainability_Metrics.json" ]; then
    echo "   • Total Production: $(python3 -c "import json; data=json.load(open('Sustainability_Metrics.json')); print(f\"{data['production_summary']['total_production_tons']:.1f} tons\")" 2>/dev/null || echo "N/A")"
    echo "   • CO2 Intensity: $(python3 -c "import json; data=json.load(open('Sustainability_Metrics.json')); print(f\"{data['carbon_footprint']['avg_co2_kg_per_ton']:.1f} kg CO2/ton\")" 2>/dev/null || echo "N/A")"
    echo "   • Energy Intensity: $(python3 -c "import json; data=json.load(open('Sustainability_Metrics.json')); print(f\"{data['energy_consumption']['avg_energy_kwh_per_ton']:.1f} kWh/ton\")" 2>/dev/null || echo "N/A")"
    echo "   • Overall Efficiency: $(python3 -c "import json; data=json.load(open('Sustainability_Metrics.json')); print(f\"{data['operational_efficiency']['sustainability_score']:.1f}/100\")" 2>/dev/null || echo "N/A")"
fi

echo ""
echo "📈 Next Steps:"
echo "   1. Review output files for data quality"
echo "   2. Import data into Metabase dashboard"
echo "   3. Set up automated pipeline scheduling"
echo "   4. Configure alerts for sustainability targets"
echo ""
echo "🔗 Dashboard Integration:"
echo "   • Copy Sustainability_Metrics.json to Metabase data source"
echo "   • Import CO2_per_ton.csv for time series analysis"
echo "   • Use efficiency_analysis.json for KPI cards"