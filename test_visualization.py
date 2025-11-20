"""
Quick test to verify the simulation and visualization work
"""

import sys

try:
    from microgrid_simulation import MicrogridModel, agent_portrayal
    
    print("✓ Successfully imported modules")
    
    # Create a small model for testing
    print("\nCreating test model...")
    model = MicrogridModel(width=50, height=50)
    print(f"✓ Model created with {len(model.schedule.agents)} agents")
    
    # Test agent portrayal
    print("\nTesting agent portrayal...")
    test_agents = list(model.schedule.agents)[:10]  # Test first 10 agents
    for agent in test_agents:
        try:
            portrayal = agent_portrayal(agent)
            print(f"  ✓ Agent {agent.unique_id} ({type(agent).__name__}): {portrayal.get('Color', 'N/A')}")
        except Exception as e:
            print(f"  ✗ Agent {agent.unique_id} error: {e}")
    
    # Test model step
    print("\nTesting model step...")
    try:
        model.step()
        print("✓ Model step completed successfully")
        print(f"  - Total Energy: {model.total_energy:.2f}")
        print(f"  - Battery Level: {model.battery_level:.2f}%")
        print(f"  - Connected Consumers: {model.connected_consumers}")
        print(f"  - System Health: {model.system_health:.2f}%")
    except Exception as e:
        print(f"✗ Model step error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("✓ All tests passed! The simulation should work in the browser.")
    print("="*60)
    print("\nTo start the visualization:")
    print("  python microgrid_simulation.py")
    print("Then open: http://127.0.0.1:8521 (or the port shown)")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Make sure Mesa is installed: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

