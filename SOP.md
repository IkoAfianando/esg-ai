# ESG AI Profile - Standard Operating Procedure
## Ameritex Pipe Manufacturing Sustainability Analysis

### Overview
This SOP outlines the process for generating sustainability and ESG metrics from Ameritex Pipe's APMS production data. The workflow transforms raw manufacturing data into actionable carbon footprint and efficiency insights.

---

## Phase 1: Data Collection & Validation

### 1.1 Source Data Extraction
```bash
# Extract APMS data from MongoDB dump
bsondump dump/apms-today/timerlogs.bson > 10_normalization/timerlogs_raw.json
bsondump dump/apms-today/machines.bson > 10_normalization/machines_raw.json
bsondump dump/apms-today/parts.bson > 10_normalization/parts_raw.json
```

### 1.2 Data Quality Validation
**Required Checks:**
- [ ] Production volume (`details.tons`) > 0 and < 100 tons
- [ ] Cycle time (`time`) between 1 second and 24 hours
- [ ] Timestamps are valid and chronological
- [ ] Machine IDs exist in machines collection
- [ ] Status values are in expected set: ["Gain", "Loss", "New Session", "End Production"]

**Validation Script Location:** `10_normalization/validate_input.py`

---

## Phase 2: Data Normalization

### 2.1 Time Standardization
**Input:** Raw epoch milliseconds  
**Output:** ISO 8601 datetime strings in America/Chicago timezone

```python
# Example transformation
startedAt: 1756801042383 → "2025-09-01T14:30:42-05:00"
```

### 2.2 Weight Standardization
**Target Unit:** Metric tons  
**Conversions:**
- Pounds to metric tons: `value * 0.000453592`
- Keep existing tons as-is

### 2.3 Energy Estimation Model
**Machine Class Power Ratings (Estimated):**
- "50 Ton": 75 kW
- "Variant 4000": 120 kW  
- "Variant 6000": 180 kW
- "RP1225": 90 kW
- Default: 100 kW

**Formula:** `estimated_kwh = (power_rating_kw * runtime_hours)`

---

## Phase 3: ESG Calculations

### 3.1 CO2 Footprint Calculation
**Script:** `20_calc/co2_calc.py`

**Emission Factors:**
- Electricity (Texas grid): 0.4 kg CO2/kWh
- Natural gas: 2.0 kg CO2/m³
- Process heating estimate: 0.05 m³ gas per ton product

**Core Formula:**
```python
co2_per_ton = (
    (estimated_kwh * 0.4) +  # Electricity emissions
    (tons_produced * 0.05 * 2.0)  # Process heating
) / tons_produced
```

### 3.2 Efficiency Metrics
**Production Efficiency:** `(target_rate * cycle_time) / actual_tons_produced`  
**Machine Utilization:** `active_time / total_available_time`  
**Waste Ratio:** `scrap_weight / total_material_input`

### 3.3 Water Usage Estimation
**Benchmark:** 1,000 liters per ton of pipe product  
**Source:** Industry average for steel pipe manufacturing

---

## Phase 4: Output Generation

### 4.1 Required Output Files

#### CO2_per_ton.csv
```csv
date,machine_class,tons_produced,co2_kg_per_ton,total_co2_kg
2025-09-01,Variant_4000,47.145,12.3,580.0
2025-09-01,50_Ton,3.7731,8.5,32.1
```

#### Energy_Efficiency_Report.md
- Production efficiency summary by machine class
- Uptime/downtime analysis
- Energy intensity trends
- Recommendations for optimization

#### Sustainability_Metrics.json
```json
{
  "reporting_period": "2025-09-01 to 2025-09-30",
  "total_production_tons": 1234.5,
  "total_co2_emissions_kg": 15678.9,
  "avg_co2_per_ton": 12.7,
  "energy_intensity_kwh_per_ton": 31.8,
  "machine_utilization_pct": 78.3,
  "estimated_water_usage_liters": 1234500
}
```

---

## Phase 5: Dashboard Integration

### 5.1 Metabase KPI Cards
**Key Performance Indicators:**
1. **Carbon Intensity**: kg CO2/ton (monthly trend)
2. **Production Efficiency**: % vs target (by machine class)
3. **Energy Consumption**: kWh/ton (estimated)
4. **Machine Utilization**: % uptime
5. **Waste Ratio**: % scrap vs finished product

### 5.2 Dashboard Mockup Structure
```
┌─────────────────────────────────────────┐
│ Ameritex Pipe - Sustainability Dashboard│
├─────────────────┬───────────────────────┤
│ CO2 Intensity   │ Production Efficiency │
│ 12.7 kg/ton     │ 87.3% vs target      │
├─────────────────┼───────────────────────┤
│ Energy Use      │ Machine Uptime        │
│ 31.8 kWh/ton    │ 78.3% utilization     │
├─────────────────┴───────────────────────┤
│ Monthly CO2 Emissions Trend             │
│ [Chart showing kg CO2 over time]        │
├─────────────────────────────────────────┤  
│ Production by Machine Class             │
│ [Bar chart of tons by machine type]     │
└─────────────────────────────────────────┘
```

---

## Quality Control Checkpoints

### Before Each Run
- [ ] Verify dump data is current (< 24 hours old)
- [ ] Check for new machine classes or locations
- [ ] Update emission factors if regulations change

### After Processing
- [ ] Validate output ranges (CO2/ton: 5-50 kg reasonable for manufacturing)
- [ ] Check for data gaps or anomalies
- [ ] Compare trends with previous periods

### Monthly Review
- [ ] Update power consumption estimates based on utility bills
- [ ] Review waste ratios for process improvements
- [ ] Calibrate emission factors with actual measurements when available

---

## Troubleshooting

### Common Issues
1. **Missing production data**: Check timerlogs collection for recent entries
2. **CO2 calculations seem high**: Verify emission factors and power estimates
3. **Efficiency metrics negative**: Check target rate vs actual production data
4. **Timestamp parsing errors**: Verify timezone handling in normalization

### Data Quality Alerts
- Production volumes > 100 tons (check data entry)
- Efficiency ratios > 200% (investigate target rate accuracy)
- Missing machine classifications (update machine catalog)

---

## Maintenance Schedule

**Weekly:**
- Run full ESG calculation pipeline
- Update dashboard data
- Review data quality metrics

**Monthly:**  
- Calibrate energy estimation models
- Update emission factors from EPA
- Generate executive sustainability report

**Quarterly:**
- Review and update machine power ratings
- Benchmark against industry standards
- Assess opportunities for direct energy monitoring