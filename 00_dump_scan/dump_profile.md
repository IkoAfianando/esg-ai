# APMS Dump Profile - ESG/Sustainability Analysis
## Ameritex Pipe Manufacturing System

### Data Overview
**Database Collections Analyzed:**
- `timerlogs` (11 entries) - Production tracking/efficiency data
- `machines` (9 entries) - Equipment inventory 
- `jobs` (9 entries) - Production job orders
- `parts` (5 entries) - Part specifications and weights
- `locations` - Factory/facility data
- `machineclasses` - Equipment categorization

---

### ESG-Relevant Data Fields Identified

#### 🏭 **Production Volume & Efficiency**
**Source: `timerlogs` collection**
- `details.tons` - Production output in tons per cycle
- `time` - Cycle duration (seconds)
- `targetRate` - Target production rate (units/hour)
- `status` - "Gain", "Loss", "New Session" (efficiency indicators)
- `cycle`/`globalCycle` - Production cycle tracking

**Key Finding:** Production data shows tons output per time cycle, enabling CO2/ton calculations.

#### ⚡ **Energy/Time Consumption Proxy**
**Source: `timerlogs` collection**
- `startedAt`/`endedAt` - Machine runtime timestamps
- `time` - Actual cycle time vs `targetRate`
- `stopReason` - Downtime categorization
- Machine efficiency ratios (Loss vs Gain status)

**Note:** Direct energy consumption data not found - requires calculation from runtime/efficiency.

#### 🔧 **Equipment & Production Assets**
**Source: `machines` & `machineclasses` collections**
- Machine types: "50 Ton", "Variant 4000", "Variant 6000", "RP1225"
- Location-based asset tracking
- Equipment verification status

#### 📦 **Material Usage & Waste**
**Source: `parts` collection**
- `finishGoodWeightTons`/`finishGoodWeightPounds` - Final product weight
- `cageWeightActual`/`cageWeightScrap` - Material usage/waste ratios
- `manufactureCost` - Cost per unit (potential emissions proxy)

---

### Missing ESG Data Points (Placeholders Required)

#### 🔥 **Energy Consumption**
- ❌ Direct kWh usage per machine/cycle
- ❌ Fuel consumption (natural gas, diesel, etc.)
- ❌ Electricity meter readings
- **Placeholder Approach:** Estimate from machine class + runtime

#### 🌡️ **Emissions Factors**
- ❌ CO2 emissions per kWh (regional grid factor)
- ❌ Fuel-specific emission factors
- ❌ Process-specific emissions (heating, cooling)
- **Placeholder Approach:** Use EPA/IPCC standard factors

#### 💧 **Water Usage**
- ❌ Water consumption per production cycle
- ❌ Wastewater treatment data
- **Placeholder Approach:** Industry benchmarks

#### ♻️ **Waste Management**
- ❌ Recycling rates
- ❌ Hazardous waste disposal
- **Placeholder Approach:** Calculate from `cageWeightScrap` ratios

---

### Data Quality Assessment

#### ✅ **High Quality Fields**
- Production timestamps (precise to millisecond)
- Production volumes in tons
- Machine classification and location tracking

#### ⚠️ **Medium Quality Fields**
- Part weights (some null values)
- Scrap weight tracking (inconsistent)

#### ❌ **Missing Critical ESG Data**
- Direct energy measurements
- Environmental monitoring
- Supply chain emissions (Scope 3)

---

### Calculation Opportunities

1. **Production Efficiency Ratio**: `(targetRate * time) / actual_tons`
2. **Machine Utilization**: `active_time / total_time`
3. **CO2 per Ton (Estimated)**: `estimated_energy_per_cycle * grid_emission_factor / tons_produced`
4. **Waste Ratio**: `cageWeightScrap / (cageWeightActual + cageWeightScrap)`

---

### Next Steps for ESG Dashboard
1. Normalize production data across time periods
2. Apply energy estimation models based on machine class
3. Calculate preliminary CO2 footprint using proxy data
4. Identify opportunities for direct energy measurement integration