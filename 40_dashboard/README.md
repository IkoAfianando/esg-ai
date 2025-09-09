# Ameritex Pipe - ESG Dashboard Implementation Guide

## 🎯 Dashboard Overview

This document provides guidance for implementing the Ameritex Pipe ESG Dashboard using the calculated sustainability metrics. The dashboard will be built separately as part of the broader Metabase integration.

---

## 📊 Dashboard Structure

### Main Dashboard Layout
```
┌─────────────────────────────────────────────────────────────┐
│                 Ameritex Pipe - Sustainability Dashboard    │
├─────────────────┬───────────────────┬─────────────────────┤
│ 🌱 CO2 Intensity │ ⚡ Energy Usage   │ 🏭 Production       │
│ 11.7 kg/ton     │ 30.4 kWh/ton      │ 226.5 tons         │
│ ▲ 2.1% vs target│ ▼ 5.2% vs target  │ ▲ 8.7% vs target   │
├─────────────────┼───────────────────┼─────────────────────┤
│ 📈 OEE Score    │ 🎯 Sustainability │ 💧 Water Usage     │
│ 73.2%           │ 79.1/100          │ 226,500 L          │
│ ▼ 1.8% vs target│ ▲ 3.4% vs month   │ 1,000 L/ton        │
├─────────────────┴───────────────────┴─────────────────────┤
│              Monthly CO2 Emissions Trend                    │
│ [Time series chart showing kg CO2 over time by machine]     │
├─────────────────────────────────────────────────────────────┤
│                    Machine Performance Matrix               │
│ [Heatmap: Machine vs Metrics (CO2, Energy, Efficiency)]     │
├─────────────────┬───────────────────┬─────────────────────┤
│ Production Mix  │ Energy Breakdown  │ Top Performers      │
│ [Pie chart]     │ [Stacked bar]     │ [Leaderboard]       │
└─────────────────┴───────────────────┴─────────────────────┘
```

---

## 📈 Key Performance Indicators (KPIs)

### Primary KPIs (Top Row)
1. **CO2 Intensity**
   - Metric: `avg_co2_kg_per_ton`
   - Source: `Sustainability_Metrics.json`
   - Target: < 10 kg CO2/ton
   - Format: `{value} kg/ton`

2. **Energy Usage**
   - Metric: `avg_energy_kwh_per_ton`
   - Source: `Sustainability_Metrics.json`
   - Target: < 28 kWh/ton
   - Format: `{value} kWh/ton`

3. **Production Volume**
   - Metric: `total_production_tons`
   - Source: `Sustainability_Metrics.json`
   - Format: `{value} tons`

### Secondary KPIs (Second Row)
4. **OEE Score**
   - Metric: `overall_equipment_effectiveness_pct`
   - Source: `Sustainability_Metrics.json`
   - Target: > 75%
   - Format: `{value}%`

5. **Sustainability Score**
   - Metric: `sustainability_score`
   - Source: `Sustainability_Metrics.json`
   - Target: > 85/100
   - Format: `{value}/100`

6. **Water Usage**
   - Metric: `total_liters`
   - Source: `Sustainability_Metrics.json`
   - Format: `{value:,} L`

---

## 📊 Charts and Visualizations

### 1. CO2 Emissions Trend (Time Series)
```json
{
  "chart_type": "line",
  "data_source": "CO2_per_ton.csv",
  "x_axis": "timestamp",
  "y_axis": "co2_kg_per_ton",
  "grouping": "machine_name",
  "aggregation": "daily_average",
  "target_line": 10.0
}
```

### 2. Machine Performance Matrix (Heatmap)
```json
{
  "chart_type": "heatmap",
  "data_source": "machine_performance section from Sustainability_Metrics.json",
  "rows": ["Variant 4000", "50 Ton", "Variant 6000", "RP1225", "1225-1"],
  "columns": ["co2_kg_per_ton", "energy_kwh_per_ton", "sustainability_score"],
  "color_scale": "green_to_red"
}
```

### 3. Production Mix (Pie Chart)
```json
{
  "chart_type": "pie",
  "data_source": "machine_performance.production_tons",
  "dimension": "machine_name",
  "metric": "production_tons"
}
```

### 4. Energy Breakdown (Stacked Bar)
```json
{
  "chart_type": "stacked_bar",
  "data_source": "energy_by_process from Sustainability_Metrics.json",
  "categories": ["production_kwh", "heating_kwh", "cooling_kwh", "material_handling_kwh", "quality_control_kwh"]
}
```

### 5. Top Performers (Leaderboard)
```json
{
  "chart_type": "leaderboard",
  "data_source": "machine_performance",
  "ranking_metric": "sustainability_score",
  "display_fields": ["machine_name", "sustainability_score", "co2_kg_per_ton"]
}
```

---

## 🔗 Data Integration

### Data Sources
1. **Primary**: `research/esg-ai/30_outputs/Sustainability_Metrics.json`
2. **Time Series**: `research/esg-ai/30_outputs/CO2_per_ton.csv`
3. **Detailed Analysis**: `research/esg-ai/30_outputs/efficiency_analysis.json`

### Data Refresh Schedule
- **Real-time**: Not applicable (batch processing)
- **Daily**: Morning update at 6:00 AM
- **Weekly**: Full recalculation on Sundays
- **Monthly**: Trend analysis and benchmarking

### Data Pipeline Integration
```bash
# Automated data refresh command
cd research/esg-ai/30_outputs/
./sample_pipeline_execution.sh

# Copy to Metabase data directory
cp Sustainability_Metrics.json /path/to/metabase/data/
cp CO2_per_ton.csv /path/to/metabase/data/
```

---

## 🎨 Visual Design Guidelines

### Color Scheme
- **Primary Green**: #2E8B57 (sustainability theme)
- **Warning Orange**: #FF8C00 (targets missed)
- **Critical Red**: #DC143C (urgent attention needed)
- **Neutral Gray**: #708090 (background elements)
- **Success Blue**: #4682B4 (targets exceeded)

### KPI Card Design
```css
.kpi-card {
  background: white;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.kpi-value {
  font-size: 2.5em;
  font-weight: bold;
  color: #2E8B57;
}

.kpi-trend {
  font-size: 0.9em;
  color: #708090;
}
```

### Chart Configuration
- **Grid lines**: Light gray (#E5E5E5)
- **Font family**: 'Segoe UI', Arial, sans-serif
- **Font size**: 12px for labels, 14px for titles
- **Animation**: Subtle fade-in (300ms)

---

## 📱 Responsive Design

### Breakpoints
- **Desktop**: 1200px+ (6-column layout)
- **Tablet**: 768px-1199px (3-column layout)
- **Mobile**: <768px (1-column stacked layout)

### Mobile Optimizations
1. Stack KPI cards vertically
2. Simplify charts (remove secondary metrics)
3. Use swipe navigation for chart switching
4. Larger touch targets (min 44px)

---

## 🔔 Alerts and Notifications

### Alert Conditions
1. **CO2 Intensity > 15 kg/ton**: High emissions alert
2. **Energy Usage > 40 kWh/ton**: Energy efficiency alert
3. **OEE < 60%**: Production efficiency alert
4. **Sustainability Score < 70**: Overall performance alert

### Alert Configuration
```json
{
  "alerts": [
    {
      "name": "High CO2 Emissions",
      "condition": "avg_co2_kg_per_ton > 15",
      "severity": "warning",
      "notification": "email",
      "recipients": ["sustainability@ameritexpipe.com"]
    },
    {
      "name": "Low Production Efficiency", 
      "condition": "overall_equipment_effectiveness_pct < 60",
      "severity": "critical",
      "notification": "email + sms",
      "recipients": ["operations@ameritexpipe.com"]
    }
  ]
}
```

---

## 🎯 User Personas and Use Cases

### 1. Sustainability Manager
**Needs**: Track environmental KPIs, generate compliance reports
**Key Views**: CO2 trends, energy consumption, benchmarking
**Frequency**: Daily monitoring, monthly reporting

### 2. Operations Manager  
**Needs**: Monitor production efficiency, identify bottlenecks
**Key Views**: OEE metrics, machine performance, throughput
**Frequency**: Multiple times daily

### 3. Plant Manager
**Needs**: Overall performance overview, cost optimization
**Key Views**: Summary dashboard, top performers, alerts
**Frequency**: Daily overview, weekly deep-dive

### 4. Executive Leadership
**Needs**: High-level sustainability metrics, trend analysis
**Key Views**: Executive summary, year-over-year comparisons
**Frequency**: Weekly/monthly reports

---

## 🔧 Technical Implementation

### Metabase Configuration
1. **Database Connection**: Connect to processed CSV/JSON files
2. **Data Models**: Create models for time-series and summary data
3. **Questions**: Build SQL queries for each visualization
4. **Dashboard Assembly**: Arrange charts and KPI cards
5. **Permissions**: Set up role-based access control

### Sample Metabase SQL Queries

#### CO2 Trend Query
```sql
SELECT 
    DATE(timestamp) as date,
    machine_name,
    AVG(co2_kg_per_ton) as avg_co2_intensity,
    SUM(tons_produced) as daily_production
FROM co2_per_ton 
WHERE timestamp >= NOW() - INTERVAL 30 DAY
GROUP BY DATE(timestamp), machine_name
ORDER BY date DESC;
```

#### Machine Performance Summary
```sql
SELECT 
    machine_name,
    AVG(co2_kg_per_ton) as avg_co2,
    AVG(energy_kwh_per_ton) as avg_energy,
    SUM(tons_produced) as total_production,
    COUNT(*) as cycles
FROM co2_per_ton 
GROUP BY machine_name
ORDER BY total_production DESC;
```

---

## 🚀 Deployment Checklist

### Pre-Deployment
- [ ] Data pipeline tested and validated
- [ ] Sample data generated and reviewed
- [ ] Dashboard layout approved by stakeholders
- [ ] Performance testing completed
- [ ] Security and access controls configured

### Deployment
- [ ] Database connections established
- [ ] Metabase questions created and tested
- [ ] Dashboard assembled and styled
- [ ] User permissions configured
- [ ] Alert rules activated

### Post-Deployment
- [ ] User training conducted
- [ ] Data refresh schedule activated
- [ ] Monitor dashboard performance
- [ ] Collect user feedback
- [ ] Document maintenance procedures

---

## 📚 Training and Documentation

### User Training Materials
1. **Quick Start Guide**: 15-minute dashboard overview
2. **Video Tutorials**: Screen recordings for each user persona
3. **FAQ Document**: Common questions and troubleshooting
4. **Best Practices**: How to interpret metrics and take action

### Maintenance Documentation
1. **Data Pipeline Maintenance**: Troubleshooting guide
2. **Dashboard Updates**: How to modify charts and KPIs
3. **User Management**: Adding/removing users and permissions
4. **Backup and Recovery**: Data protection procedures

---

*Last Updated: September 2025*
*Next Review: December 2025*