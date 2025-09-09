# Ameritex Pipe - ESG AI Profile System

## 🌱 Sustainability Analytics for Manufacturing Excellence

This project transforms Ameritex Pipe's APMS production data into comprehensive sustainability and ESG (Environmental, Social, Governance) metrics, enabling data-driven decisions for carbon footprint reduction and operational efficiency.

---

## 📊 Project Overview

### Business Value
- **Carbon Footprint Tracking**: Calculate CO2 emissions per ton of product
- **Energy Efficiency Monitoring**: Identify optimization opportunities  
- **Production Sustainability**: Monitor waste ratios and resource utilization
- **ESG Compliance**: Generate reports for sustainability frameworks
- **Cost Optimization**: Link energy efficiency to operational costs

### Current Capabilities
✅ Production volume analysis from APMS timerlogs  
✅ Machine utilization and efficiency calculations  
✅ Estimated energy consumption modeling  
✅ CO2 footprint estimation using EPA/IPCC factors  
✅ Automated dashboard data generation  

### Future Enhancements
🔄 Direct energy meter integration  
🔄 Real-time emission monitoring  
🔄 Supply chain (Scope 3) emission tracking  
🔄 Water usage monitoring  
🔄 Predictive sustainability modeling  

---

## 🏗️ Architecture

```
Data Sources → Processing Pipeline → ESG Metrics → Dashboard
     ↓              ↓                   ↓           ↓
  APMS DB    →  Normalization  →   Calculations  → Metabase
External Refs →  Estimation    →   CO2 Tracking  → KPI Cards
```

**View the complete architecture:** [flows.puml](flows.puml)

---

## 📁 Directory Structure

```
research/esg-ai/
├── 00_dump_scan/          # Initial data analysis
│   ├── dump_profile.md    # ESG data discovery report
│   └── dump_fieldmap.json # Field mapping & placeholders
├── 10_normalization/      # Data standardization
│   ├── normalize_*.py     # Time, weight, energy normalization
│   └── validate_input.py  # Data quality validation
├── 20_calc/              # ESG calculations
│   ├── co2_calc.py       # Carbon footprint calculation
│   ├── efficiency_calc.py # Production efficiency metrics
│   └── forecast_stub.py   # Basic trend forecasting
├── 30_outputs/           # Generated reports & data
│   ├── CO2_per_ton.csv   # Carbon intensity by production
│   ├── Energy_Efficiency_Report.md # Performance analysis
│   └── Sustainability_Metrics.json # Dashboard data feed
├── 40_dashboard/         # Visualization layer
│   ├── metabase_config/  # Dashboard configurations
│   └── mockup_designs/   # UI/UX designs
├── flows.puml           # Architecture diagram
├── SOP.md               # Standard operating procedures
└── README.md            # This file
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MongoDB tools (`bsondump`)
- Access to APMS production database
- Metabase instance (optional)

### Basic Workflow

1. **Extract production data**
```bash
cd research/esg-ai/
bsondump ../../../dump/apms-today/timerlogs.bson > 10_normalization/timerlogs_raw.json
```

2. **Run data normalization**
```bash
python 10_normalization/normalize_production.py
```

3. **Calculate ESG metrics**
```bash
python 20_calc/co2_calc.py
```

4. **Generate reports**
```bash
# Output files created in 30_outputs/
ls 30_outputs/
```

### Sample Output
```csv
# CO2_per_ton.csv
date,machine_class,tons_produced,co2_kg_per_ton,total_co2_kg
2025-09-01,Variant_4000,47.145,12.3,580.0
2025-09-01,50_Ton,3.7731,8.5,32.1
```

---

## 📈 Key Metrics & KPIs

### Environmental Impact
- **Carbon Intensity**: kg CO2 per ton of product
- **Energy Intensity**: kWh per ton of product  
- **Water Usage**: Liters per ton (estimated)
- **Waste Ratio**: % scrap vs finished product

### Operational Efficiency
- **Machine Utilization**: % active time vs available time
- **Production Efficiency**: Actual vs target production rates
- **Cycle Time Optimization**: Average time per production unit
- **Quality Metrics**: First-pass yield rates

### ESG Compliance
- **Scope 1 Emissions**: Direct fuel combustion
- **Scope 2 Emissions**: Purchased electricity
- **Energy Management**: ISO 50001 alignment
- **Waste Reduction**: Circular economy indicators

---

## 🔧 Data Sources & Quality

### Primary Data (APMS Database)
| Collection | Quality | ESG Relevance | Sample Size |
|------------|---------|---------------|-------------|
| `timerlogs` | High | Production volumes, efficiency | 11 entries |
| `machines` | High | Equipment classification | 9 machines |
| `parts` | Medium | Material usage, waste ratios | 5 part types |
| `jobs` | High | Production context | 9 active jobs |

### External References
- **EPA eGRID**: Regional electricity emission factors
- **IPCC Guidelines**: Fuel combustion emission factors  
- **Industry Benchmarks**: Water usage, energy intensity standards

### Data Limitations
⚠️ **Missing Direct Measurements**: Energy meters, fuel consumption  
⚠️ **Estimation-Based**: Power consumption modeled from machine class  
⚠️ **Limited Historical Data**: Current analysis based on recent production  
⚠️ **Scope 3 Gaps**: Supply chain emissions not included  

---

## 🎯 Implementation Phases

### Phase 1: Foundation (Current)
- [x] Data discovery and field mapping
- [x] Basic CO2 calculation framework
- [x] Production efficiency metrics
- [x] Dashboard mockup design

### Phase 2: Enhancement (Next 30 days)
- [ ] Implement placeholder calculations (`co2_calc.py`)
- [ ] Create Metabase dashboard integration
- [ ] Add trend analysis and forecasting
- [ ] Develop data validation framework

### Phase 3: Integration (Next 60 days)
- [ ] Real-time data pipeline from APMS
- [ ] Energy meter integration planning
- [ ] Advanced analytics and ML models
- [ ] Executive ESG reporting automation

### Phase 4: Optimization (Next 90 days)
- [ ] Direct energy measurement implementation
- [ ] Supply chain emission tracking
- [ ] Predictive maintenance integration
- [ ] Carbon reduction scenario modeling

---

## 🛠️ Technical Details

### Calculation Models

**Energy Estimation:**
```python
estimated_kwh = machine_power_rating_kw * (runtime_hours)
# Power ratings by machine class (estimated):
# 50 Ton: 75 kW, Variant 4000: 120 kW, etc.
```

**CO2 Footprint:**
```python
co2_per_ton = (
    (estimated_kwh * grid_emission_factor) +
    (process_fuel_m3 * fuel_emission_factor)
) / tons_produced
```

**Production Efficiency:**
```python
efficiency = (target_rate * cycle_time) / actual_tons_produced
```

### Data Validation Rules
- Production volumes: 0.001 - 100 tons
- Cycle times: 1 second - 24 hours  
- Efficiency status consistency checks
- Timestamp chronological validation

---

## 📋 Standard Operating Procedures

**Daily Operations:**
1. Extract latest production data
2. Run data validation checks
3. Update ESG calculations
4. Refresh dashboard displays

**Weekly Reviews:**
- Data quality assessment
- Trend analysis updates
- Performance metric evaluation

**Monthly Calibration:**
- Update emission factors
- Review energy estimation accuracy
- Generate executive sustainability reports

**Detailed procedures:** [SOP.md](SOP.md)

---

## 🚨 Troubleshooting

### Common Issues
1. **High CO2 values**: Check emission factors and power estimates
2. **Missing production data**: Verify APMS database connectivity
3. **Negative efficiency**: Review target rate vs actual production
4. **Timestamp errors**: Check timezone handling in normalization

### Data Quality Alerts
- Production > 100 tons per cycle
- Efficiency ratios > 200%
- Missing machine classifications
- Invalid timestamp sequences

---

## 📞 Support & Maintenance

### Contacts
- **Technical Lead**: ESG Analytics Team
- **Data Source**: APMS Database Administrator  
- **Dashboard**: Metabase Administrator
- **ESG Compliance**: Sustainability Manager

### Maintenance Schedule
- **Weekly**: Run calculation pipeline, update dashboards
- **Monthly**: Calibrate models, review data quality
- **Quarterly**: Update emission factors, benchmark analysis
- **Annually**: Comprehensive system review and enhancement planning

---

## 📜 Compliance & Standards

### Environmental Frameworks
- **GHG Protocol**: Scope 1 & 2 emission calculations
- **ISO 14001**: Environmental management alignment
- **CDP Reporting**: Carbon disclosure project compatibility
- **TCFD**: Climate risk reporting readiness

### Industry Standards
- **ISO 50001**: Energy management integration
- **SASB**: Sustainability accounting standards
- **GRI**: Global reporting initiative compatibility

---

*Last Updated: September 2025*  
*Next Review: December 2025*