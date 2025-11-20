"""
Simple test script to verify the simulation can be imported and initialized
"""

try:
    from microgrid_simulation import (
        MicrogridModel, SolarPanelAgent, WindTurbineAgent, BatteryAgent, 
        HouseholdAgent, IndustrialAgent, DiagnosticMobileAgent,
        RepairMobileAgent, EnergyAuditorMobileAgent, SecurityMobileAgent
    )
    
    print("✓ Successfully imported all modules")
    
    # Try to create a model instance
    model = MicrogridModel(width=50, height=50)
    print("✓ Successfully created model instance")
    
    # Check agent counts
    
    solar_count = sum(1 for agent in model.schedule.agents 
                     if isinstance(agent, SolarPanelAgent))
    wind_count = sum(1 for agent in model.schedule.agents 
                    if isinstance(agent, WindTurbineAgent))
    household_count = sum(1 for agent in model.schedule.agents 
                         if isinstance(agent, HouseholdAgent))
    mobile_count = sum(1 for agent in model.schedule.agents 
                      if isinstance(agent, (DiagnosticMobileAgent, RepairMobileAgent, 
                                           EnergyAuditorMobileAgent, SecurityMobileAgent)))
    
    print(f"✓ Model initialized with {len(model.schedule.agents)} agents:")
    print(f"  - {solar_count} Solar Panels")
    print(f"  - {wind_count} Wind Turbines")
    print(f"  - {household_count} Households")
    print(f"  - {mobile_count} Mobile Agents")
    
    # Try to run one step
    model.step()
    print("✓ Successfully ran one simulation step")
    
    print("\n✅ All tests passed! The simulation is ready to run.")
    print("\nTo start the visualization, run:")
    print("  python microgrid_simulation.py")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Make sure Mesa is installed: pip install -r requirements.txt")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

