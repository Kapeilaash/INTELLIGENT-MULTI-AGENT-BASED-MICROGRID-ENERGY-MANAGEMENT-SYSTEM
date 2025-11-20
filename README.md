# MESA-Powered Smart Microgrid Simulation with NetLogo-Style Visualization

## Project Title: "Agent-Based Microgrid: Visualizing Butterfly Effects in Energy Systems"

## 🎨 NetLogo-Style Design

This simulation features a **NetLogo-style visual appearance** while using Mesa for the simulation engine. All colors, shapes, and visual elements are designed to match the bright, high-contrast aesthetic of NetLogo simulations.

## Overview

This project creates a Mesa simulation with NetLogo-style visualization that demonstrates:
- ✅ Real-time agent movements and interactions
- ✅ Butterfly effect visualization through cascading color changes
- ✅ Mobile agent migration with visible paths
- ✅ Dynamic energy flows between components
- ✅ Emergency states and recovery patterns

## Features

### NetLogo-Style Visualization

This simulation uses **NetLogo-style visualization** with:
- ✅ **Bright, saturated colors** - High contrast for clear visibility
- ✅ **Simple geometric shapes** - Circles and rectangles
- ✅ **Bold text labels** - Clear agent identification
- ✅ **High contrast design** - Easy to distinguish agent types
- ✅ **Color-coded status** - Instant visual feedback

### Visual Components

- **Solar Panels** (🟡): Bright gold rectangles when operational, dark red when broken
- **Wind Turbines** (🌬️): Bright blue circles with "W" label
- **Battery** (🔋): Large rectangle - bright green (full), yellow (medium), red (low)
- **Households** (🏠): Small green rectangles when powered, bright red when off
- **Industrial Zones** (🏭): Bright blue rectangles with "I" label
- **Grid Connection** (🔌): Bright purple circle with "G" label
- **Emergency Generator** (⚡): Bright orange circle with "E" label when active

### Mobile Agents

- **🚀 Diagnostic Agent** (Bright Red Circle): Identifies and diagnoses broken equipment
- **🛠️ Repair Agent** (Bright Orange Square): Repairs broken equipment
- **📊 Energy Auditor** (Bright Purple Square): Optimizes energy distribution
- **🛡️ Security Agent** (Navy Blue Circle): Patrols critical infrastructure

### Simulation Phases

1. **Phase 0: Normal Operation** - GREEN WORLD
   - All components operational
   - Battery at 80% capacity
   - All consumers powered

2. **Phase 1: Initial Fault** - LOCALIZED RED
   - Random equipment failures
   - Diagnostic agents dispatched
   - Battery level starts decreasing

3. **Phase 2: First Cascade** - ORANGE WAVES
   - Grid stress detected
   - Low-priority consumers disconnected
   - Mobile agents in motion

4. **Phase 3: Compound Failure** - MULTI-COLOR CHAOS
   - Multiple equipment failures
   - Emergency generator activation
   - System-wide impact visible

5. **Phase 4: Emergency Response** - MOBILE AGENT SWARM
   - All mobile agents active
   - Repair operations in progress
   - System stabilization attempts

6. **Phase 5: Recovery** - GRADUAL GREEN RETURN
   - Equipment repairs complete
   - Consumers reconnected
   - System returns to normal

## Installation

1. **Install Python** (3.8 or higher)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Simulation

1. **Start the simulation:**
   ```bash
   python microgrid_simulation.py
   ```

2. **Open your browser:**
   - Navigate to `http://127.0.0.1:8521`
   - The simulation will automatically start

3. **Interactive Controls:**
   - **Speed Control**: Adjust simulation speed using the slider
   - **Pause/Resume**: Control simulation flow
   - **Agent Inspection**: Click on agents to see details (if supported)

## Visual Features

### NetLogo-Style Color Coding

- **Bright Green (#00FF00)**: Healthy, operational, optimal, full battery
- **Bright Yellow (#FFFF00)**: Warning, medium battery level
- **Bright Orange (#FF6600)**: Critical, emergency generator active, repair agents
- **Bright Red (#FF0000)**: Broken, disconnected, critical failure, diagnostic agents
- **Bright Blue (#0066FF)**: Wind turbines, industrial zones
- **Bright Purple (#9932CC)**: Grid connection, energy auditor
- **Gold (#FFD700)**: Solar panels (operational)
- **Navy Blue (#000080)**: Security agents

### Butterfly Effect Visualization

- **Red Flash**: Initial fault detection
- **Orange Ripples**: First-level impact
- **Yellow Circles**: Second-level impact
- **Background Color Change**: System-wide impact
- **Cascading Color Changes**: Shows propagation of effects

### Real-time Metrics

The simulation displays:
- **Total Energy**: Total energy production
- **Battery Level**: Battery charge percentage
- **Connected Consumers**: Number of powered consumers
- **Butterfly Index**: Length of cascade chain
- **System Health**: Overall system health score (0-100%)

## System Architecture

### Grid Layout (50x50)

```
╔═══════════════════════════════════════════════════════════╗
║  SOLAR FARM    WIND FARM     BATTERY BANK    GRID CONNEC  ║
║  (10,40)       (30,40)       (40,30)         (45,45)      ║
║  🟡🟡🟡         🌬️🌬️          🔋              🔌           ║
║                                                           ║
║  HOUSEHOLD SECTOR           INDUSTRIAL ZONE               ║
║  (10,20) to (20,30)        (30,10) to (40,20)            ║
║  🏠🏠🏠🏠🏠                   🏭🏭🏭                     ║
║                                                           ║
║  MOBILE AGENT BASE          EMERGENCY GENERATOR           ║
║  (5,5)                      (45,5)                       ║
║  🚀                          ⚡                           ║
╚═══════════════════════════════════════════════════════════╝
```

## Agent Behaviors

### Stationary Agents

- **Solar Panels**: Generate energy with random weather variations, can break randomly
- **Wind Turbines**: Generate energy with wind speed variations, can break randomly
- **Battery**: Stores energy, charges from production, discharges to consumers
- **Households**: Consume energy, disconnect when battery is low (if low priority)
- **Industrial**: Consume more energy, higher priority than households
- **Grid Connection**: Imports energy when battery is low
- **Emergency Generator**: Activates automatically when battery is critically low

### Mobile Agents

- **Diagnostic Agent**: 
  - Detects broken equipment
  - Moves to broken equipment
  - Diagnoses issues
  - Returns to base

- **Repair Agent**:
  - Receives repair assignments
  - Moves to broken equipment
  - Repairs equipment faster than diagnostic
  - Returns to base

- **Energy Auditor**:
  - Patrols key infrastructure
  - Optimizes energy distribution
  - Reduces consumption of low-priority consumers when needed

- **Security Agent**:
  - Patrols critical infrastructure
  - Monitors battery, grid connection, and emergency generator

## Educational Value

This simulation demonstrates:
- **Agent-Based Modeling**: Multiple agent types with different behaviors
- **Butterfly Effects**: How small disruptions cascade through the system
- **Mobile Agent Coordination**: How mobile agents respond to system events
- **System Dynamics**: Real-time energy flows and system state changes
- **Emergency Response**: How systems recover from failures
- **Complex Systems**: Emergent behavior from simple agent rules

## Customization

You can customize the simulation by modifying:
- Agent failure rates (break_chance)
- Battery capacity and charge/discharge rates
- Energy demand of consumers
- Mobile agent behavior and priorities
- Grid size and component positions
- Visualization colors and shapes

## Troubleshooting

### Port Already in Use
If port 8521 is already in use, modify the `server.port` value in `microgrid_simulation.py`

### Visualization Not Loading
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that your browser supports JavaScript
- Try a different browser if issues persist

### Agents Not Moving
- Mobile agents only move when they have missions
- Check that equipment failures are occurring (random events)
- Increase failure rates in agent classes if needed

## License

This project is provided as-is for educational purposes.

## Contributing

Feel free to extend this simulation with:
- Additional agent types
- More complex failure scenarios
- Advanced visualization features
- Data export capabilities
- Multi-agent communication protocols

## References

- [Mesa Documentation](https://mesa.readthedocs.io/)
- [NetLogo Documentation](https://ccl.northwestern.edu/netlogo/)
- Agent-Based Modeling principles
- Complex Systems theory

#   I N T E L L I G E N T - M U L T I - A G E N T - B A S E D - M I C R O G R I D - E N E R G Y - M A N A G E M E N T - S Y S T E M  
 #   I N T E L L I G E N T - M U L T I - A G E N T - B A S E D - M I C R O G R I D - E N E R G Y - M A N A G E M E N T - S Y S T E M  
 