"""
MESA-Powered Smart Microgrid Simulation with NetLogo-Style Visualization
Agent-Based Microgrid: Visualizing Butterfly Effects in Energy Systems
"""

import mesa
import mesa.visualization
from mesa.visualization.modules import CanvasGrid, ChartModule

# Import Mesa 2.x parameter classes
from mesa.visualization.UserParam import Slider, Checkbox, Choice, NumberInput

# Try to import TextElement, create a simple base class if not available
try:
    from mesa.visualization.modules import TextElement
except ImportError:
    try:
        from mesa.visualization.TextVisualization import TextElement
    except ImportError:
        # Create a simple TextElement base class if not available
        class TextElement:
            def __init__(self):
                pass
            def render(self, model):
                return ""
from enum import Enum
import random


class AgentType(Enum):
    SOLAR = "solar"
    WIND = "wind"
    BATTERY = "battery"
    HOUSEHOLD = "household"
    INDUSTRIAL = "industrial"
    DIAGNOSTIC = "diagnostic"
    REPAIR = "repair"
    AUDITOR = "auditor"
    SECURITY = "security"


class MicrogridModel(mesa.Model):
    """Main model for the microgrid simulation"""
    
    def __init__(
        self,
        width=50,
        height=50,
        # Essential parameters only
        num_solar_panels=3,
        num_wind_turbines=3,
        battery_capacity=1000,
        num_households=50,
        num_factories=30,
        sunlight_intensity=0.8,
        wind_speed=6,
        disaster_type="None",
        failure_probability=0.005
    ):
        super().__init__()
        # Store dimensions first
        self.width = width
        self.height = height
        
        # Create grid and schedule
        self.grid = mesa.space.MultiGrid(width, height, torus=True)
        self.schedule = mesa.time.RandomActivation(self)
        self.running = True
        self.current_time = 0
        self.butterfly_impact = 0  # Current impact level (starts at 0)
        self.max_impact = 1000     # Maximum impact level
        
        # Store essential parameters only
        # Solar (with defaults for removed parameters)
        self.num_solar_panels = num_solar_panels
        self.solar_efficiency = 0.18  # Default 18% efficiency
        self.solar_area = 1.6  # Default 1.6 m²
        
        # Wind (with defaults for removed parameters)
        self.num_wind_turbines = num_wind_turbines
        self.turbine_radius = 20  # Default 20m radius
        self.cut_in_speed = 3  # Default 3 m/s
        self.rated_speed = 12  # Default 12 m/s
        
        # Battery (with defaults for removed parameters)
        self.battery_capacity = battery_capacity
        self.battery_charge_rate = 50  # Default 50 kW
        self.battery_discharge_rate = 100  # Default 100 kW
        self.battery_efficiency = 0.95  # Default 95% efficiency
        
        # Households (with defaults for removed parameters)
        self.num_households = num_households
        self.base_load_household = 0.8  # Default 0.8 kW
        self.peak_multiplier = 1.5  # Default 1.5x
        
        # Industrial (with defaults for removed parameters)
        self.num_factories = num_factories
        self.factory_load = 30  # Default 30 kW
        
        # Environment/Weather
        self.sunlight_intensity = sunlight_intensity
        self.wind_speed = wind_speed
        self.temperature = 28  # Default 28°C
        
        # Disaster
        self.disaster_type = disaster_type
        self.disaster_strength = 5  # Default strength if disaster is active
        
        # Failure
        self.failure_probability = failure_probability
        self.failure_duration = 20  # Default 20 steps
        
        # Grid (with defaults)
        self.grid_import_limit = 100  # Default 100 kW
        self.grid_export_limit = 100  # Default 100 kW
        
        # Simulation controls (with defaults)
        self.step_delay = 50  # Default 50ms
        self.time_of_day = 12  # Default noon
        self.simulation_days = 1  # Default 1 day
        
        # Component positions (calculated based on grid size - relative to dimensions)
        self.solar_positions = self._calculate_solar_positions()
        self.wind_positions = self._calculate_wind_positions()
        
        # Calculate positions relative to grid size to avoid out-of-bounds errors
        # Battery: near top-right area (80% width, 60% height)
        self.battery_position = (min(int(self.width * 0.8), self.width - 1), 
                                 min(int(self.height * 0.6), self.height - 1))
        
        # Grid connection: top-right corner (90% width, 90% height)
        self.grid_connection_position = (min(int(self.width * 0.9), self.width - 1), 
                                         min(int(self.height * 0.9), self.height - 1))
        
        # Base: bottom-left area (10% width, 10% height)
        self.base_position = (max(1, int(self.width * 0.1)), 
                              max(1, int(self.height * 0.1)))
        
        # Emergency generator: top-right area (90% width, 10% height)
        self.emergency_generator_position = (min(int(self.width * 0.9), self.width - 1), 
                                            max(1, int(self.height * 0.1)))
        
        # Initialize components
        self.initialize_agents()
        
        # Data collection
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Total_Energy": lambda m: m.total_energy,
                "Battery_Level": lambda m: m.battery_level,
                "Connected_Consumers": lambda m: m.connected_consumers,
                "Butterfly_Index": lambda m: m.butterfly_index,
                "System_Health": lambda m: m.system_health
            }
        )
        
        # Background color for butterfly effect - NetLogo style (white)
        self.background_color = "#FFFFFF"
    
    def _calculate_solar_positions(self):
        """Calculate positions for solar panels based on current parameters"""
        positions = []
        start_x, start_y = 10, min(40, self.height - 5)
        max_per_row = min(10, (self.width - start_x) // 2)
        
        for i in range(min(self.num_solar_panels, 100)):  # Limit to reasonable number
            x = start_x + (i % max_per_row) * 2
            y = start_y - (i // max_per_row) * 2
            if 0 <= x < self.width and 0 <= y < self.height:
                positions.append((x, y))
        return positions if positions else [(min(10, self.width-1), min(40, self.height-1))]  # Default if none
    
    def _calculate_wind_positions(self):
        """Calculate positions for wind turbines based on current parameters"""
        positions = []
        start_x, start_y = min(30, self.width - 10), min(40, self.height - 5)
        max_per_row = min(10, (self.width - start_x) // 2)
        
        for i in range(min(self.num_wind_turbines, 100)):  # Limit to reasonable number
            x = start_x + (i % max_per_row) * 2
            y = start_y - (i // max_per_row) * 2
            if 0 <= x < self.width and 0 <= y < self.height:
                positions.append((x, y))
        return positions if positions else [(min(30, self.width-1), min(40, self.height-1))]  # Default if none
    
    @property
    def total_energy(self):
        """Calculate total energy production"""
        total = 0
        for agent in self.schedule.agents:
            if hasattr(agent, 'energy_output') and agent.energy_output > 0:
                total += agent.energy_output
        return total
    
    @property
    def battery_level(self):
        """Get battery charge level as percentage"""
        batteries = [agent for agent in self.schedule.agents 
                    if isinstance(agent, BatteryAgent)]
        if batteries:
            battery = batteries[0]
            return (battery.charge_level / battery.capacity) * 100
        return 0
    
    @property
    def connected_consumers(self):
        """Count connected consumers"""
        return sum(1 for agent in self.schedule.agents 
                  if isinstance(agent, (HouseholdAgent, IndustrialAgent)) and agent.powered)
    
    @property
    def butterfly_index(self):
        """Get current butterfly effect impact level"""
        # Calculate based on active problems and their cascading effects
        impact = 0
        
        # Count broken equipment (failures create cascading effects)
        broken_solar = sum(1 for agent in self.schedule.agents 
                          if isinstance(agent, SolarPanelAgent) and not agent.operational)
        broken_wind = sum(1 for agent in self.schedule.agents 
                         if isinstance(agent, WindTurbineAgent) and not agent.operational)
        
        # Each broken generator creates cascading impact
        impact += broken_solar * 20  # 20 points per broken solar panel
        impact += broken_wind * 30   # 30 points per broken wind turbine
        
        # Battery critical state creates cascading effects
        battery = next((agent for agent in self.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        if battery:
            if battery.charge_level < battery.capacity * 0.1:
                impact += 50  # Critical battery = high impact
            elif battery.charge_level < battery.capacity * 0.2:
                impact += 20  # Low battery = medium impact
        
        # Disconnected consumers (cascading effect of energy shortage)
        total_consumers = sum(1 for agent in self.schedule.agents 
                             if isinstance(agent, (HouseholdAgent, IndustrialAgent)))
        connected = sum(1 for agent in self.schedule.agents 
                       if isinstance(agent, (HouseholdAgent, IndustrialAgent)) and agent.powered)
        disconnected = total_consumers - connected
        impact += disconnected * 2  # 2 points per disconnected consumer
        
        # Emergency generator active (indicates system stress)
        emergency_gen = next((agent for agent in self.schedule.agents 
                             if isinstance(agent, EmergencyGeneratorAgent)), None)
        if emergency_gen and emergency_gen.active:
            impact += 30  # Emergency generator = significant impact
        
        # Update the stored impact level
        self.butterfly_impact = min(impact, self.max_impact)
        return int(self.butterfly_impact)
    
    @property
    def system_health(self):
        """Calculate system health score (0-100)"""
        # Based on operational components, battery level, and connected consumers
        operational_solar = sum(1 for agent in self.schedule.agents 
                               if isinstance(agent, SolarPanelAgent) and agent.operational)
        total_solar = sum(1 for agent in self.schedule.agents 
                         if isinstance(agent, SolarPanelAgent))
        
        operational_wind = sum(1 for agent in self.schedule.agents 
                              if isinstance(agent, WindTurbineAgent) and agent.operational)
        total_wind = sum(1 for agent in self.schedule.agents 
                        if isinstance(agent, WindTurbineAgent))
        
        solar_score = (operational_solar / total_solar * 100) if total_solar > 0 else 0
        wind_score = (operational_wind / total_wind * 100) if total_wind > 0 else 0
        battery_score = self.battery_level
        
        total_consumers = sum(1 for agent in self.schedule.agents 
                             if isinstance(agent, (HouseholdAgent, IndustrialAgent)))
        consumer_score = (self.connected_consumers / total_consumers * 100) if total_consumers > 0 else 0
        
        return (solar_score * 0.3 + wind_score * 0.3 + battery_score * 0.2 + consumer_score * 0.2)
    
    def initialize_agents(self):
        """Initialize all agents in the simulation - called when model is created/reset"""
        # Clear any existing agents first (in case of reset)
        # Remove all agents from grid and schedule
        if hasattr(self, 'schedule') and self.schedule is not None:
            agents_to_remove = list(self.schedule.agents)
            for agent in agents_to_remove:
                try:
                    if hasattr(self, 'grid') and self.grid is not None:
                        self.grid.remove_agent(agent)
                except:
                    pass  # Agent might not be on grid
        
        # Create fresh schedule
        self.schedule = mesa.time.RandomActivation(self)
        
        # Ensure grid is properly initialized (recreate if needed or dimensions changed)
        if not hasattr(self, 'grid') or self.grid is None:
            self.grid = mesa.space.MultiGrid(self.width, self.height, torus=True)
        elif self.grid.width != self.width or self.grid.height != self.height:
            # Grid dimensions changed, recreate grid
            self.grid = mesa.space.MultiGrid(self.width, self.height, torus=True)
        
        # Recalculate positions based on current parameters
        self.solar_positions = self._calculate_solar_positions()
        self.wind_positions = self._calculate_wind_positions()
        
        # Recalculate fixed positions based on current grid size
        self.battery_position = (min(int(self.width * 0.8), self.width - 1), 
                                 min(int(self.height * 0.6), self.height - 1))
        self.grid_connection_position = (min(int(self.width * 0.9), self.width - 1), 
                                         min(int(self.height * 0.9), self.height - 1))
        self.base_position = (max(1, int(self.width * 0.1)), 
                              max(1, int(self.height * 0.1)))
        self.emergency_generator_position = (min(int(self.width * 0.9), self.width - 1), 
                                            max(1, int(self.height * 0.1)))
        
        agent_id = 0
        
        # Create Solar Panels (using parameter) - validate positions
        for i, pos in enumerate(self.solar_positions):
            if i >= self.num_solar_panels:
                break
            # Validate position is within grid bounds
            if 0 <= pos[0] < self.width and 0 <= pos[1] < self.height:
                try:
                    # Calculate capacity based on area and efficiency
                    capacity = self.solar_area * 1000 * self.solar_efficiency  # kW
                    agent = SolarPanelAgent(agent_id, self, pos, capacity=capacity)
                    agent.efficiency = self.solar_efficiency
                    agent.break_chance = self.failure_probability
                    self.schedule.add(agent)
                    self.grid.place_agent(agent, pos)
                    agent_id += 1
                except Exception as e:
                    print(f"Error creating solar panel at {pos}: {e}")
                    agent_id += 1  # Still increment to avoid ID conflicts
        
        # Create Wind Turbines (using parameter) - validate positions
        for i, pos in enumerate(self.wind_positions):
            if i >= self.num_wind_turbines:
                break
            # Validate position is within grid bounds
            if 0 <= pos[0] < self.width and 0 <= pos[1] < self.height:
                try:
                    # Calculate capacity based on turbine radius and wind speed
                    # Power = 0.5 * air_density * pi * r^2 * v^3 * efficiency
                    # Simplified: capacity proportional to radius^2
                    capacity = (self.turbine_radius ** 2) * 0.15  # kW
                    agent = WindTurbineAgent(agent_id, self, pos, capacity=capacity)
                    agent.break_chance = self.failure_probability
                    self.schedule.add(agent)
                    self.grid.place_agent(agent, pos)
                    agent_id += 1
                except Exception as e:
                    print(f"Error creating wind turbine at {pos}: {e}")
                    agent_id += 1  # Still increment to avoid ID conflicts
        
        # Create Battery (using parameters) - validate position first
        if (0 <= self.battery_position[0] < self.width and 
            0 <= self.battery_position[1] < self.height):
            try:
                battery = BatteryAgent(
                    agent_id, self, self.battery_position,
                    capacity=self.battery_capacity,
                    charge_rate=self.battery_charge_rate,
                    discharge_rate=self.battery_discharge_rate,
                    efficiency=self.battery_efficiency
                )
                self.schedule.add(battery)
                self.grid.place_agent(battery, self.battery_position)
                agent_id += 1
            except Exception as e:
                print(f"Error creating battery at {self.battery_position}: {e}")
                agent_id += 1
        
        # Create Grid Connection (using parameters) - validate position first
        if (0 <= self.grid_connection_position[0] < self.width and 
            0 <= self.grid_connection_position[1] < self.height):
            try:
                grid_conn = GridConnectionAgent(agent_id, self, self.grid_connection_position)
                grid_conn.import_limit = self.grid_import_limit
                grid_conn.export_limit = self.grid_export_limit
                self.schedule.add(grid_conn)
                self.grid.place_agent(grid_conn, self.grid_connection_position)
                agent_id += 1
            except Exception as e:
                print(f"Error creating grid connection at {self.grid_connection_position}: {e}")
                agent_id += 1
        
        # Create Emergency Generator - validate position first
        if (0 <= self.emergency_generator_position[0] < self.width and 
            0 <= self.emergency_generator_position[1] < self.height):
            try:
                emergency_gen = EmergencyGeneratorAgent(agent_id, self, self.emergency_generator_position)
                self.schedule.add(emergency_gen)
                self.grid.place_agent(emergency_gen, self.emergency_generator_position)
                agent_id += 1
            except Exception as e:
                print(f"Error creating emergency generator at {self.emergency_generator_position}: {e}")
                agent_id += 1
        
        # Create Households (using parameter) - validate positions
        household_count = 0
        max_x = min(21, self.width)
        max_y = min(31, self.height)
        for x in range(10, max_x):
            for y in range(20, max_y):
                if household_count < self.num_households:
                    # Validate position is within grid bounds
                    if 0 <= x < self.width and 0 <= y < self.height:
                        # Calculate demand based on time of day and peak multiplier
                        time_factor = 1.0
                        hour = (self.time_of_day + (self.current_time // 60)) % 24
                        if 6 <= hour <= 22:  # Daytime
                            time_factor = self.peak_multiplier if 18 <= hour <= 20 else 1.0
                        demand = self.base_load_household * time_factor
                        agent = HouseholdAgent(agent_id, self, (x, y), energy_demand=demand)
                        self.schedule.add(agent)
                        self.grid.place_agent(agent, (x, y))
                        agent_id += 1
                        household_count += 1
        
        # Create Industrial Zones (using parameter) - validate positions
        industrial_count = 0
        max_x_ind = min(41, self.width)
        max_y_ind = min(21, self.height)
        for x in range(30, max_x_ind):
            for y in range(10, max_y_ind):
                if industrial_count < self.num_factories:
                    # Validate position is within grid bounds
                    if 0 <= x < self.width and 0 <= y < self.height:
                        agent = IndustrialAgent(agent_id, self, (x, y), energy_demand=self.factory_load)
                        self.schedule.add(agent)
                        self.grid.place_agent(agent, (x, y))
                        agent_id += 1
                        industrial_count += 1
        
        # Create Mobile Agents - validate base position first
        if (0 <= self.base_position[0] < self.width and 
            0 <= self.base_position[1] < self.height):
            # Diagnostic Agent
            diagnostic = DiagnosticMobileAgent(agent_id, self, self.base_position)
            self.schedule.add(diagnostic)
            self.grid.place_agent(diagnostic, self.base_position)
            agent_id += 1
            
            # Repair Agent
            repair = RepairMobileAgent(agent_id, self, self.base_position)
            self.schedule.add(repair)
            self.grid.place_agent(repair, self.base_position)
            agent_id += 1
            
            # Energy Auditor
            auditor = EnergyAuditorMobileAgent(agent_id, self, self.base_position)
            self.schedule.add(auditor)
            self.grid.place_agent(auditor, self.base_position)
            # Setup patrol route after placing on grid (so pos is set)
            if hasattr(auditor, 'setup_patrol_route'):
                auditor.setup_patrol_route()
            agent_id += 1
            
            # Security Agent
            security = SecurityMobileAgent(agent_id, self, self.base_position)
            self.schedule.add(security)
            self.grid.place_agent(security, self.base_position)
            # Setup patrol route after placing on grid (so pos is set)
            if hasattr(security, 'setup_patrol_route'):
                security.setup_patrol_route()
            agent_id += 1
        
        # Verify agents were created
        total_agents = len(self.schedule.agents)
        if total_agents == 0:
            print("WARNING: No agents were created during initialization!")
        else:
            print(f"Initialized {total_agents} agents successfully")
    
    def reset(self):
        """Reset the model to initial state - called by Mesa when reset button is pressed"""
        # Reset simulation state
        self.current_time = 0
        self.butterfly_impact = 0
        self.running = True
        self.background_color = "#FFFFFF"
        
        # Clear and reinitialize all agents
        self.initialize_agents()
        
        # Reset data collector
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Total_Energy": lambda m: m.total_energy,
                "Battery_Level": lambda m: m.battery_level,
                "Connected_Consumers": lambda m: m.connected_consumers,
                "Butterfly_Index": lambda m: m.butterfly_index,
                "System_Health": lambda m: m.system_health
            }
        )
    
    def step(self):
        """Advance the model by one step"""
        self.current_time += 1
        
        # Apply disaster effects if active
        if self.disaster_type != "None":
            self._apply_disaster_effects()
        
        self.schedule.step()
        
        # Update background color based on system health - NetLogo style
        health = self.system_health
        if health < 30:
            self.background_color = "#FF6B6B"  # Bright red - NetLogo style
        elif health < 50:
            self.background_color = "#FFD93D"  # Bright yellow - NetLogo style
        elif health < 70:
            self.background_color = "#6BCF7F"  # Bright green - NetLogo style
        else:
            self.background_color = "#FFFFFF"  # White - NetLogo style
        
        # Collect data
        self.datacollector.collect(self)
    
    def _apply_disaster_effects(self):
        """Apply disaster effects based on disaster type"""
        # Use default disaster strength (5) when disaster is active
        strength = self.disaster_strength
        
        if self.disaster_type == "Storm":
            # Reduce wind turbine efficiency, increase failure chance
            for agent in self.schedule.agents:
                if isinstance(agent, WindTurbineAgent):
                    if self.random.random() < (strength * 0.01):
                        agent.breakdown()
        elif self.disaster_type == "Flood":
            # Reduce solar panel efficiency
            self.sunlight_intensity = max(0.1, self.sunlight_intensity - (strength * 0.05))
        elif self.disaster_type == "Heatwave":
            # Increase consumption, reduce solar efficiency
            self.temperature += strength * 0.5
            self.sunlight_intensity = min(1.0, self.sunlight_intensity + (strength * 0.02))
            # Increase household demand
            for agent in self.schedule.agents:
                if isinstance(agent, HouseholdAgent):
                    agent.energy_demand *= (1 + strength * 0.1)
        elif self.disaster_type == "Tsunami":
            # Severe damage - high chance of equipment failure
            for agent in self.schedule.agents:
                if isinstance(agent, (SolarPanelAgent, WindTurbineAgent)):
                    if self.random.random() < (strength * 0.1):
                        agent.breakdown()


class SolarPanelAgent(mesa.Agent):
    """Solar panel agent that generates energy"""
    
    def __init__(self, unique_id, model, pos, capacity=100):
        super().__init__(unique_id, model)
        self.capacity = capacity
        self.efficiency = 0.85
        self.operational = True
        self.energy_output = capacity * self.efficiency
        self.break_chance = 0.005  # 0.5% chance of failure per step
        self.repair_time = 0
        self.flash_count = 0  # For visualization flashing
        
    def step(self):
        """Update agent state"""
        # Simulate random failures (butterfly effect trigger)
        if self.operational and self.random.random() < self.break_chance:
            self.breakdown()
        
        # Handle repair time
        if not self.operational and self.repair_time > 0:
            self.repair_time -= 1
            if self.repair_time == 0:
                self.repair()
        
        # Adjust output based on efficiency and weather (using model parameters)
        if self.operational:
            # Use model's sunlight_intensity parameter
            sunlight = self.model.sunlight_intensity
            # Add small random variation
            weather_factor = sunlight * (0.9 + (self.random.random() * 0.2))  # ±10% variation
            self.energy_output = self.capacity * self.efficiency * weather_factor
        else:
            self.energy_output = self.capacity * self.efficiency * 0.4  # Reduced output when broken
        
        # Flash effect for visualization
        if self.flash_count > 0:
            self.flash_count -= 1
    
    def breakdown(self):
        """Handle breakdown event"""
        self.operational = False
        self.efficiency = 0.4  # Reduced output
        self.repair_time = self.model.failure_duration  # Use model parameter
        self.flash_count = 3  # Flash 3 times
        # Impact is calculated automatically in butterfly_index property
        
        # Trigger diagnostic agent
        mobile_agents = [agent for agent in self.model.schedule.agents 
                        if isinstance(agent, DiagnosticMobileAgent)]
        for agent in mobile_agents:
            if agent.state == "IDLE":
                agent.assign_mission(self)
                break
    
    def repair(self):
        """Repair the solar panel"""
        self.operational = True
        self.efficiency = self.model.solar_efficiency  # Restore to model efficiency
        # Impact is calculated automatically in butterfly_index property


class WindTurbineAgent(mesa.Agent):
    """Wind turbine agent that generates energy"""
    
    def __init__(self, unique_id, model, pos, capacity=150):
        super().__init__(unique_id, model)
        self.capacity = capacity
        self.efficiency = 0.75
        self.operational = True
        self.energy_output = capacity * self.efficiency
        self.break_chance = 0.003  # 0.3% chance of failure per step
        self.repair_time = 0
        self.rotation_speed = 1.0  # For visualization animation
    
    def step(self):
        """Update agent state"""
        # Simulate random failures
        if self.operational and self.random.random() < self.break_chance:
            self.breakdown()
        
        # Handle repair time
        if not self.operational and self.repair_time > 0:
            self.repair_time -= 1
            if self.repair_time == 0:
                self.repair()
        
        # Adjust output based on wind speed (using model parameter)
        if self.operational:
            # Use model's wind_speed parameter
            model_wind = self.model.wind_speed
            # Calculate power based on wind speed (simplified cubic relationship)
            if model_wind < self.model.cut_in_speed:
                wind_factor = 0  # Below cut-in speed
            elif model_wind > self.model.rated_speed:
                wind_factor = 1.0  # At rated power
            else:
                # Linear interpolation between cut-in and rated
                wind_factor = (model_wind - self.model.cut_in_speed) / (self.model.rated_speed - self.model.cut_in_speed)
            
            # Add small random variation
            wind_factor *= (0.95 + (self.random.random() * 0.1))  # ±5% variation
            self.energy_output = self.capacity * self.efficiency * wind_factor
            self.rotation_speed = wind_factor
        else:
            self.energy_output = 0
            self.rotation_speed = 0
    
    def breakdown(self):
        """Handle breakdown event"""
        self.operational = False
        self.repair_time = self.model.failure_duration  # Use model parameter
        # Impact is calculated automatically in butterfly_index property
        
        # Trigger diagnostic agent
        mobile_agents = [agent for agent in self.model.schedule.agents 
                        if isinstance(agent, DiagnosticMobileAgent)]
        for agent in mobile_agents:
            if agent.state == "IDLE":
                agent.assign_mission(self)
                break
    
    def repair(self):
        """Repair the wind turbine"""
        self.operational = True
        # Impact is calculated automatically in butterfly_index property


class BatteryAgent(mesa.Agent):
    """Battery agent that stores energy"""
    
    def __init__(self, unique_id, model, pos, capacity=1000, charge_rate=50, discharge_rate=100, efficiency=0.95):
        super().__init__(unique_id, model)
        self.capacity = capacity
        self.charge_level = capacity * 0.8  # Start 80% full
        self.charge_rate = charge_rate
        self.discharge_rate = discharge_rate
        self.efficiency = efficiency  # Round-trip efficiency
        self.flash_border = 0  # For visualization
    
    def step(self):
        """Update battery state"""
        # Get total energy production and consumption
        production = sum(agent.energy_output for agent in self.model.schedule.agents 
                        if hasattr(agent, 'energy_output') and agent.energy_output > 0)
        
        consumption = sum(agent.energy_demand for agent in self.model.schedule.agents 
                         if hasattr(agent, 'energy_demand') and agent.powered)
        
        # Emergency generator contribution
        emergency_gen = next((agent for agent in self.model.schedule.agents 
                             if isinstance(agent, EmergencyGeneratorAgent)), None)
        if emergency_gen and emergency_gen.active:
            production += emergency_gen.energy_output
        
        # Charge or discharge battery (with efficiency)
        net_energy = production - consumption
        if net_energy > 0:
            # Charging (apply efficiency)
            charge_amount = min(net_energy, self.charge_rate) * self.efficiency
            self.charge_level = min(self.capacity, self.charge_level + charge_amount)
        else:
            # Discharging (energy loss already accounted in efficiency)
            discharge_amount = min(abs(net_energy), self.discharge_rate)
            self.charge_level = max(0, self.charge_level - discharge_amount)
        
        # Trigger butterfly effect if battery critical
        if self.charge_level < self.capacity * 0.1:
            self.flash_border = 3
            # Impact is calculated automatically in butterfly_index property
        
        # Flash border for visualization
        if self.flash_border > 0:
            self.flash_border -= 1
        
        # Disconnect low-priority consumers if battery is low
        if self.charge_level < self.capacity * 0.2:
            for agent in self.model.schedule.agents:
                if isinstance(agent, (HouseholdAgent, IndustrialAgent)):
                    if agent.priority == 3:  # Low priority
                        agent.powered = False


class HouseholdAgent(mesa.Agent):
    """Household consumer agent"""
    
    def __init__(self, unique_id, model, pos, energy_demand=10):
        super().__init__(unique_id, model)
        self.energy_demand = energy_demand
        self.powered = True
        self.priority = self.random.randint(1, 3)  # 1=high, 2=medium, 3=low priority
        self.optimal = True
    
    def step(self):
        """Update household state"""
        # Check battery level
        battery = next((agent for agent in self.model.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        
        if battery:
            # Reconnect if battery is sufficient and we were disconnected
            if not self.powered and battery.charge_level > battery.capacity * 0.3:
                self.powered = True
                # Impact is calculated automatically in butterfly_index property
            # Disconnect low priority if battery is critical
            elif self.powered and battery.charge_level < battery.capacity * 0.15 and self.priority == 3:
                self.powered = False
                # Impact is calculated automatically in butterfly_index property
            
            # Optimal status
            self.optimal = battery.charge_level > battery.capacity * 0.5


class IndustrialAgent(mesa.Agent):
    """Industrial consumer agent"""
    
    def __init__(self, unique_id, model, pos, energy_demand=30):
        super().__init__(unique_id, model)
        self.energy_demand = energy_demand
        self.powered = True
        self.priority = 2  # Medium priority
        self.active = True
        self.smoke_level = 0  # For visualization
    
    def step(self):
        """Update industrial agent state"""
        battery = next((agent for agent in self.model.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        
        if battery:
            # Industrial has higher priority, disconnect only in extreme cases
            if self.powered and battery.charge_level < battery.capacity * 0.1:
                self.powered = False
                self.active = False
                # Impact is calculated automatically in butterfly_index property
            elif not self.powered and battery.charge_level > battery.capacity * 0.4:
                self.powered = True
                self.active = True
                # Impact is calculated automatically in butterfly_index property
        
        # Smoke animation
        if self.active and self.powered:
            self.smoke_level = min(10, self.smoke_level + 1)
        else:
            self.smoke_level = max(0, self.smoke_level - 1)


class GridConnectionAgent(mesa.Agent):
    """Grid connection agent"""
    
    def __init__(self, unique_id, model, pos):
        super().__init__(unique_id, model)
        self.connected = True
        self.energy_import = 0
        self.import_limit = 100  # Default, will be set by model
        self.export_limit = 100  # Default, will be set by model
    
    def step(self):
        """Update grid connection"""
        # Simulate grid availability
        battery = next((agent for agent in self.model.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        
        if battery and battery.charge_level < battery.capacity * 0.2:
            # Import energy from grid if available (using import_limit parameter)
            if self.connected:
                self.energy_import = min(self.import_limit, 50)  # Use parameter or default
                battery.charge_level = min(battery.capacity, battery.charge_level + self.energy_import)
        else:
            self.energy_import = 0


class EmergencyGeneratorAgent(mesa.Agent):
    """Emergency generator agent"""
    
    def __init__(self, unique_id, model, pos):
        super().__init__(unique_id, model)
        self.active = False
        self.energy_output = 200
        self.activation_threshold = 0.15  # Activate when battery < 15%
        self.flash_count = 0
    
    def step(self):
        """Update emergency generator"""
        battery = next((agent for agent in self.model.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        
        if battery:
            # Activate if battery is critically low
            if battery.charge_level < battery.capacity * self.activation_threshold and not self.active:
                self.active = True
                self.flash_count = 5  # Flash when activating
                # Impact is calculated automatically in butterfly_index property
            # Deactivate if battery is sufficiently charged
            elif battery.charge_level > battery.capacity * 0.4 and self.active:
                self.active = False
                # Impact is calculated automatically in butterfly_index property
        
        # Flash effect
        if self.flash_count > 0:
            self.flash_count -= 1


class DiagnosticMobileAgent(mesa.Agent):
    """Mobile diagnostic agent"""
    
    def __init__(self, unique_id, model, base_pos):
        super().__init__(unique_id, model)
        self.base_pos = base_pos
        self.target_pos = None
        self.target_agent = None
        self.mission = None
        self.state = "IDLE"  # IDLE, MOVING, WORKING, RETURNING
        self.path = []
        self.work_time = 0
    
    def step(self):
        """Update mobile agent state"""
        if self.state == "IDLE":
            self.find_mission()
        elif self.state == "MOVING":
            self.move_to_target()
        elif self.state == "WORKING":
            self.work_on_mission()
        elif self.state == "RETURNING":
            self.return_to_base()
    
    def find_mission(self):
        """Find a mission (broken equipment)"""
        broken_agents = [agent for agent in self.model.schedule.agents 
                        if hasattr(agent, 'operational') and not agent.operational]
        
        if broken_agents:
            target = broken_agents[0]
            self.assign_mission(target)
    
    def assign_mission(self, target_agent):
        """Assign a mission to repair an agent"""
        self.target_agent = target_agent
        self.target_pos = target_agent.pos
        self.mission = f"Repair_{target_agent.unique_id}"
        self.state = "MOVING"
        self.calculate_path()
    
    def calculate_path(self):
        """Calculate path to target"""
        self.path = []
        current = self.pos
        
        max_steps = 100  # Prevent infinite loops
        steps = 0
        
        while current != self.target_pos and steps < max_steps:
            dx = 0
            dy = 0
            
            # Move toward target
            if self.target_pos[0] > current[0]:
                dx = 1
            elif self.target_pos[0] < current[0]:
                dx = -1
            
            if self.target_pos[1] > current[1]:
                dy = 1
            elif self.target_pos[1] < current[1]:
                dy = -1
            
            # Wrap around for toroidal grid
            new_x = (current[0] + dx) % self.model.grid.width
            new_y = (current[1] + dy) % self.model.grid.height
            current = (new_x, new_y)
            self.path.append(current)
            steps += 1
    
    def move_to_target(self):
        """Move toward target"""
        if self.path:
            next_pos = self.path.pop(0)
            self.model.grid.move_agent(self, next_pos)
            
            if self.pos == self.target_pos:
                self.state = "WORKING"
                self.work_time = 5  # Work for 5 steps
        else:
            # If no path, try direct move
            if self.pos == self.target_pos:
                self.state = "WORKING"
                self.work_time = 5
    
    def work_on_mission(self):
        """Work on the mission"""
        self.work_time -= 1
        
        if self.work_time <= 0:
            # Complete repair
            if self.target_agent and hasattr(self.target_agent, 'repair_time'):
                # Reduce repair time significantly
                self.target_agent.repair_time = max(0, self.target_agent.repair_time - 10)
            
            self.state = "RETURNING"
            self.target_pos = self.base_pos
            self.target_agent = None
            self.mission = None
            self.calculate_path()
    
    def return_to_base(self):
        """Return to base"""
        self.move_to_target()
        if self.pos == self.base_pos:
            self.state = "IDLE"


class RepairMobileAgent(mesa.Agent):
    """Mobile repair agent"""
    
    def __init__(self, unique_id, model, base_pos):
        super().__init__(unique_id, model)
        self.base_pos = base_pos
        self.target_pos = None
        self.target_agent = None
        self.mission = None
        self.state = "IDLE"
        self.path = []
        self.work_time = 0
    
    def step(self):
        """Update repair agent"""
        if self.state == "IDLE":
            self.find_mission()
        elif self.state == "MOVING":
            self.move_to_target()
        elif self.state == "WORKING":
            self.work_on_mission()
        elif self.state == "RETURNING":
            self.return_to_base()
    
    def find_mission(self):
        """Find broken equipment that needs repair"""
        broken_agents = [agent for agent in self.model.schedule.agents 
                        if hasattr(agent, 'operational') and not agent.operational]
        
        if broken_agents:
            target = broken_agents[0]
            self.target_agent = target
            self.target_pos = target.pos
            self.mission = f"Repair_{target.unique_id}"
            self.state = "MOVING"
            self.calculate_path()
    
    def calculate_path(self):
        """Calculate path to target"""
        self.path = []
        current = self.pos
        max_steps = 100
        steps = 0
        
        while current != self.target_pos and steps < max_steps:
            dx = 0
            dy = 0
            
            if self.target_pos[0] > current[0]:
                dx = 1
            elif self.target_pos[0] < current[0]:
                dx = -1
            
            if self.target_pos[1] > current[1]:
                dy = 1
            elif self.target_pos[1] < current[1]:
                dy = -1
            
            new_x = (current[0] + dx) % self.model.grid.width
            new_y = (current[1] + dy) % self.model.grid.height
            current = (new_x, new_y)
            self.path.append(current)
            steps += 1
    
    def move_to_target(self):
        """Move toward target"""
        if self.path:
            next_pos = self.path.pop(0)
            self.model.grid.move_agent(self, next_pos)
            
            if self.pos == self.target_pos:
                self.state = "WORKING"
                self.work_time = 3  # Repair faster than diagnostic
        else:
            if self.pos == self.target_pos:
                self.state = "WORKING"
                self.work_time = 3
    
    def work_on_mission(self):
        """Repair the equipment"""
        self.work_time -= 1
        
        if self.work_time <= 0:
            # Complete repair
            if self.target_agent:
                if hasattr(self.target_agent, 'repair'):
                    self.target_agent.repair()
                elif hasattr(self.target_agent, 'operational'):
                    self.target_agent.operational = True
                    if hasattr(self.target_agent, 'efficiency'):
                        self.target_agent.efficiency = 0.85
            
            self.state = "RETURNING"
            self.target_pos = self.base_pos
            self.target_agent = None
            self.mission = None
            self.calculate_path()
    
    def return_to_base(self):
        """Return to base"""
        self.move_to_target()
        if self.pos == self.base_pos:
            self.state = "IDLE"


class EnergyAuditorMobileAgent(mesa.Agent):
    """Mobile energy auditor agent"""
    
    def __init__(self, unique_id, model, base_pos):
        super().__init__(unique_id, model)
        self.base_pos = base_pos
        self.patrol_route = []
        self.route_index = 0
        self.state = "PATROLLING"
        self.path = []
        self.target_pos = base_pos  # Initialize target_pos
        # Note: setup_patrol_route() called after placement on grid
    
    def setup_patrol_route(self):
        """Setup patrol route to check key components"""
        self.patrol_route = [
            self.model.battery_position,
            self.model.solar_positions[0],
            self.model.wind_positions[0],
            self.model.grid_connection_position,
            self.base_pos
        ]
        self.route_index = 0
        if self.patrol_route:
            self.target_pos = self.patrol_route[0]
            self.calculate_path()
    
    def step(self):
        """Update auditor agent"""
        if self.state == "PATROLLING":
            # Ensure patrol route is set up
            if not self.patrol_route:
                self.setup_patrol_route()
            
            if not self.patrol_route:
                # If still no route, stay at base
                return
            
            if not self.path:
                # Reached checkpoint, move to next
                if len(self.patrol_route) > 0:
                    self.route_index = (self.route_index + 1) % len(self.patrol_route)
                    self.target_pos = self.patrol_route[self.route_index]
                    self.calculate_path()
            else:
                next_pos = self.path.pop(0)
                self.model.grid.move_agent(self, next_pos)
                
                # Optimize energy distribution when at battery
                if self.pos == self.model.battery_position:
                    self.optimize_distribution()
    
    def calculate_path(self):
        """Calculate path to next checkpoint"""
        self.path = []
        current = self.pos
        max_steps = 100
        steps = 0
        
        while current != self.target_pos and steps < max_steps:
            dx = 0
            dy = 0
            
            if self.target_pos[0] > current[0]:
                dx = 1
            elif self.target_pos[0] < current[0]:
                dx = -1
            
            if self.target_pos[1] > current[1]:
                dy = 1
            elif self.target_pos[1] < current[1]:
                dy = -1
            
            new_x = (current[0] + dx) % self.model.grid.width
            new_y = (current[1] + dy) % self.model.grid.height
            current = (new_x, new_y)
            self.path.append(current)
            steps += 1
    
    def optimize_distribution(self):
        """Optimize energy distribution"""
        # Reduce consumption of low-priority consumers if battery is low
        battery = next((agent for agent in self.model.schedule.agents 
                       if isinstance(agent, BatteryAgent)), None)
        
        if battery and battery.charge_level < battery.capacity * 0.3:
            for agent in self.model.schedule.agents:
                if isinstance(agent, HouseholdAgent) and agent.priority == 3:
                    agent.energy_demand = max(5, agent.energy_demand - 2)


class SecurityMobileAgent(mesa.Agent):
    """Mobile security agent"""
    
    def __init__(self, unique_id, model, base_pos):
        super().__init__(unique_id, model)
        self.base_pos = base_pos
        self.patrol_route = []
        self.route_index = 0
        self.state = "PATROLLING"
        self.path = []
        self.target_pos = base_pos  # Initialize target_pos
        # Note: setup_patrol_route() called after placement on grid
    
    def setup_patrol_route(self):
        """Setup security patrol route"""
        # Patrol around critical infrastructure
        self.patrol_route = [
            self.model.battery_position,
            self.model.grid_connection_position,
            self.model.emergency_generator_position,
            self.base_pos
        ]
        self.route_index = 0
        if self.patrol_route:
            self.target_pos = self.patrol_route[0]
            self.calculate_path()
    
    def step(self):
        """Update security agent"""
        if self.state == "PATROLLING":
            # Ensure patrol route is set up
            if not self.patrol_route:
                self.setup_patrol_route()
            
            if not self.patrol_route:
                # If still no route, stay at base
                return
            
            if not self.path:
                # Reached checkpoint, move to next
                if len(self.patrol_route) > 0:
                    self.route_index = (self.route_index + 1) % len(self.patrol_route)
                    self.target_pos = self.patrol_route[self.route_index]
                    self.calculate_path()
            else:
                next_pos = self.path.pop(0)
                self.model.grid.move_agent(self, next_pos)
    
    def calculate_path(self):
        """Calculate path to next checkpoint"""
        self.path = []
        current = self.pos
        max_steps = 100
        steps = 0
        
        while current != self.target_pos and steps < max_steps:
            dx = 0
            dy = 0
            
            if self.target_pos[0] > current[0]:
                dx = 1
            elif self.target_pos[0] < current[0]:
                dx = -1
            
            if self.target_pos[1] > current[1]:
                dy = 1
            elif self.target_pos[1] < current[1]:
                dy = -1
            
            new_x = (current[0] + dx) % self.model.grid.width
            new_y = (current[1] + dy) % self.model.grid.height
            current = (new_x, new_y)
            self.path.append(current)
            steps += 1


# Visualization Functions - NetLogo Style
# NetLogo-style: Bright colors, thick borders (simulated), simple shapes, high contrast

def agent_portrayal(agent):
    """Portray agent for visualization in NetLogo style"""
    # Default portrayal with NetLogo-style bright colors
    portrayal = {"Shape": "circle", "Filled": "true", "Layer": 1, "r": 0.8}
    
    # Safety check - ensure agent has necessary attributes
    try:
        # Check if agent has a pos attribute (should always have one on the grid)
        if not hasattr(agent, 'pos'):
            return portrayal  # Return default if agent is not properly initialized
        
        if isinstance(agent, SolarPanelAgent):
            # NetLogo-style: Bright yellow when operational, dark red when broken
            if agent.operational:
                # Bright yellow/orange - NetLogo style
                portrayal["Color"] = "#FFD700"  # Gold - bright and saturated
            else:
                portrayal["Color"] = "#8B0000"  # Dark red - NetLogo style broken
            
            portrayal["Shape"] = "rect"
            portrayal["w"] = 1.0
            portrayal["h"] = 1.0
            portrayal["Filled"] = "true"
            
            # Flash effect - bright red flash
            if agent.flash_count > 0:
                portrayal["Color"] = "#FF0000"  # Bright red flash
        
        elif isinstance(agent, WindTurbineAgent):
            if agent.operational:
                # NetLogo-style: Bright blue
                portrayal["Color"] = "#0066FF"  # Bright blue
            else:
                portrayal["Color"] = "#666666"  # Gray when broken
            portrayal["Shape"] = "circle"
            portrayal["r"] = 1.0
            portrayal["Filled"] = "true"
            portrayal["text"] = "W"
            portrayal["text_color"] = "white"
        
        elif isinstance(agent, BatteryAgent):
            fill_ratio = agent.charge_level / agent.capacity
            # NetLogo-style: Bright green, yellow, red with high contrast
            if fill_ratio > 0.5:
                portrayal["Color"] = "#00FF00"  # Bright green
            elif fill_ratio > 0.2:
                portrayal["Color"] = "#FFFF00"  # Bright yellow
            else:
                portrayal["Color"] = "#FF0000"  # Bright red
            
            portrayal["Shape"] = "rect"
            portrayal["w"] = 1.4
            portrayal["h"] = 1.4
            portrayal["Filled"] = "true"
            portrayal["text"] = f"{int(fill_ratio*100)}%"
            portrayal["text_color"] = "black"  # Black text for contrast
            
            # Flash border when critical - bright orange
            if agent.flash_border > 0:
                portrayal["Color"] = "#FF6600"  # Bright orange
        
        elif isinstance(agent, HouseholdAgent):
            # NetLogo-style: Bright green when powered, bright red when off
            if agent.powered:
                if agent.optimal:
                    portrayal["Color"] = "#00FF00"  # Bright green
                else:
                    portrayal["Color"] = "#90EE90"  # Light green
            else:
                portrayal["Color"] = "#FF0000"  # Bright red
            portrayal["Shape"] = "rect"
            portrayal["w"] = 0.7
            portrayal["h"] = 0.7
            portrayal["Filled"] = "true"
        
        elif isinstance(agent, IndustrialAgent):
            # NetLogo-style: Bright blue when active, dark red when off
            if agent.powered and agent.active:
                portrayal["Color"] = "#0000FF"  # Bright blue
            elif agent.powered:
                portrayal["Color"] = "#4169E1"  # Royal blue
            else:
                portrayal["Color"] = "#8B0000"  # Dark red
            portrayal["Shape"] = "rect"
            portrayal["w"] = 0.9
            portrayal["h"] = 0.9
            portrayal["Filled"] = "true"
            portrayal["text"] = "I"
            portrayal["text_color"] = "white"
        
        elif isinstance(agent, GridConnectionAgent):
            # NetLogo-style: Bright purple
            portrayal["Color"] = "#9932CC"  # Dark orchid - bright purple
            portrayal["Shape"] = "circle"
            portrayal["r"] = 1.2
            portrayal["Filled"] = "true"
            portrayal["text"] = "G"
            portrayal["text_color"] = "white"
            portrayal["Layer"] = 1
        
        elif isinstance(agent, EmergencyGeneratorAgent):
            # NetLogo-style: Bright orange when active, dark gray when off
            if agent.active:
                if agent.flash_count > 0:
                    portrayal["Color"] = "#FFFF00"  # Bright yellow flash
                else:
                    portrayal["Color"] = "#FF6600"  # Bright orange
            else:
                portrayal["Color"] = "#555555"  # Dark gray
            portrayal["Shape"] = "circle"
            portrayal["r"] = 1.4
            portrayal["Filled"] = "true"
            portrayal["text"] = "E"
            portrayal["text_color"] = "black"
        
        elif isinstance(agent, DiagnosticMobileAgent):
            # NetLogo-style: Bright red circle
            portrayal["Color"] = "#FF0000"  # Bright red
            portrayal["Shape"] = "circle"
            portrayal["r"] = 0.6
            portrayal["Filled"] = "true"
            portrayal["Layer"] = 2
            portrayal["text"] = "D"
            portrayal["text_color"] = "white"
        
        elif isinstance(agent, RepairMobileAgent):
            # NetLogo-style: Bright orange square
            portrayal["Color"] = "#FF6600"  # Bright orange
            portrayal["Shape"] = "rect"
            portrayal["w"] = 0.7
            portrayal["h"] = 0.7
            portrayal["Filled"] = "true"
            portrayal["Layer"] = 2
            portrayal["text"] = "R"
            portrayal["text_color"] = "white"
        
        elif isinstance(agent, EnergyAuditorMobileAgent):
            # NetLogo-style: Bright purple square
            portrayal["Color"] = "#9932CC"  # Dark orchid - bright purple
            portrayal["Shape"] = "rect"
            portrayal["w"] = 0.7
            portrayal["h"] = 0.7
            portrayal["Filled"] = "true"
            portrayal["Layer"] = 2
            portrayal["text"] = "A"
            portrayal["text_color"] = "white"
        
        elif isinstance(agent, SecurityMobileAgent):
            # NetLogo-style: Bright navy blue circle
            portrayal["Color"] = "#000080"  # Navy blue
            portrayal["Shape"] = "circle"
            portrayal["r"] = 0.6
            portrayal["Filled"] = "true"
            portrayal["Layer"] = 2
            portrayal["text"] = "S"
            portrayal["text_color"] = "white"
        else:
            # Default for any unknown agent type - NetLogo gray
            portrayal["Color"] = "#808080"  # Gray
            portrayal["Shape"] = "circle"
            portrayal["r"] = 0.5
            portrayal["Filled"] = "true"
            portrayal["text"] = "?"
            portrayal["text_color"] = "white"
        
        # Ensure all required keys are present
        if "Filled" not in portrayal:
            portrayal["Filled"] = "true"
        if "Layer" not in portrayal:
            portrayal["Layer"] = 1
        
        return portrayal
    except Exception as e:
        # If there's any error in portrayal, return a safe default
        print(f"Error portraying agent {agent.unique_id if hasattr(agent, 'unique_id') else 'unknown'}: {e}")
        return {"Shape": "circle", "Color": "#808080", "Filled": "true", "Layer": 1, "r": 0.5}


class SystemHealthElement(TextElement):
    """Text element to display system health - NetLogo style"""
    
    def render(self, model):
        health = model.system_health
        # NetLogo-style bright colors
        if health > 70:
            color = "#00FF00"  # Bright green
        elif health > 40:
            color = "#FF6600"  # Bright orange
        else:
            color = "#FF0000"  # Bright red
        return f'<div style="color: {color}; font-weight: bold; font-size: 16px;">System Health: {health:.1f}%</div>'


class ButterflyEffectElement(TextElement):
    """Text element to display butterfly effect impact level - NetLogo style"""
    
    def render(self, model):
        impact = model.butterfly_index
        # Determine impact status - NetLogo-style bright colors
        if impact == 0:
            status = "Normal (No cascading effects)"
            color = "#00FF00"  # Bright green
        elif impact < 50:
            status = "Low Impact (Minor cascading effects)"
            color = "#FFFF00"  # Bright yellow
        elif impact < 150:
            status = "Medium Impact (Moderate cascading effects)"
            color = "#FF6600"  # Bright orange
        else:
            status = "High Impact (Severe cascading effects)"
            color = "#FF0000"  # Bright red
        
        return f'<div style="color: {color}; font-weight: bold; font-size: 16px;">Butterfly Impact Level: {impact}<br>Status: {status}</div>'


# Create visualization
grid = CanvasGrid(agent_portrayal, 50, 50, 700, 700)

# NetLogo-style bright chart colors
chart = ChartModule([
    {"Label": "Total_Energy", "Color": "#0066FF"},      # Bright blue
    {"Label": "Battery_Level", "Color": "#00FF00"},     # Bright green
    {"Label": "Connected_Consumers", "Color": "#FF0000"}, # Bright red
    {"Label": "Butterfly_Index", "Color": "#9932CC"},    # Bright purple
    {"Label": "System_Health", "Color": "#FF6600"}       # Bright orange
])

system_health_element = SystemHealthElement()
butterfly_effect_element = ButterflyEffectElement()

# Model parameters with Mesa 2.x parameter classes - Essential Input Features Only
model_params = {
    # Grid size
    "width": Slider("Grid Width", 50, 20, 100, 5),
    "height": Slider("Grid Height", 50, 20, 100, 5),
    
    # -----------------------------
    # 🌞 SOLAR SYSTEM
    # -----------------------------
    "num_solar_panels": Slider("Number of Solar Panels", 3, 0, 50, 1),
    
    # -----------------------------
    # 🌬 WIND SYSTEM
    # -----------------------------
    "num_wind_turbines": Slider("Number of Wind Turbines", 3, 0, 30, 1),
    
    # -----------------------------
    # 🔋 BATTERY STORAGE
    # -----------------------------
    "battery_capacity": Slider("Battery Capacity (kWh)", 1000, 50, 2000, 50),
    
    # -----------------------------
    # 🏠 CONSUMERS
    # -----------------------------
    "num_households": Slider("Number of Households", 50, 0, 200, 5),
    "num_factories": Slider("Number of Factories", 30, 0, 100, 1),
    
    # -----------------------------
    # 🌦 WEATHER CONDITIONS
    # -----------------------------
    "sunlight_intensity": Slider("Sunlight Intensity (0-1)", 0.8, 0, 1, 0.05),
    "wind_speed": Slider("Wind Speed (m/s)", 6, 0, 25, 1),
    
    # -----------------------------
    # ⚠ DISASTER
    # -----------------------------
    "disaster_type": Choice("Disaster Type", "None", choices=["None", "Storm", "Flood", "Heatwave", "Tsunami"]),
    
    # -----------------------------
    # ⚙ FAILURE SYSTEM
    # -----------------------------
    "failure_probability": Slider("Failure Probability", 0.005, 0.0, 0.2, 0.001)
}

server = mesa.visualization.ModularServer(
    MicrogridModel,
    [grid, chart, system_health_element, butterfly_effect_element],
    "Smart Microgrid Simulation - Butterfly Effects in Energy Systems",
    model_params
)

# Port will be set dynamically in the main block below
# Don't set a default port here to avoid conflicts

if __name__ == "__main__":
    import socket
    import sys
    
    def is_port_free(port):
        """Check if a port is free by trying to bind to it"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as test_socket:
                # Don't set SO_REUSEADDR - we want to know if port is truly free
                test_socket.bind(('127.0.0.1', port))
                # If bind succeeds, port is free
                return True
        except OSError:
            # If bind fails, port is in use
            return False
    
    def find_free_port(start_port=8521, max_attempts=20):
        """Find a free port starting from start_port"""
        for i in range(max_attempts):
            port = start_port + i
            if is_port_free(port):
                return port
        return None
    
    # Try to find a free port
    port = find_free_port(8521)
    if port is None:
        print("=" * 60)
        print("❌ ERROR: Could not find a free port in range 8521-8540")
        print("=" * 60)
        print("\nPlease close other applications or restart your computer")
        print("\nTo close existing Python processes, run:")
        print("  taskkill /F /IM python.exe")
        sys.exit(1)
    
    server.port = port
    
    print("=" * 60)
    print("Smart Microgrid Simulation - Butterfly Effects in Energy Systems")
    print("=" * 60)
    print(f"Starting server on port {port}...")
    print(f"Open your browser to http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop the simulation")
    print("=" * 60)
    print()
    
    try:
        server.launch()
    except KeyboardInterrupt:
        print("\n\nSimulation stopped by user.")
        sys.exit(0)
    except OSError as e:
        error_msg = str(e)
        if "10048" in error_msg or "Only one usage" in error_msg or "Address already in use" in error_msg:
            print(f"\n❌ ERROR: Port {port} is already in use.")
            print("\nPossible solutions:")
            print("  1. Close other Python processes:")
            print("     taskkill /F /IM python.exe")
            print("  2. Wait 30-60 seconds (ports may be in TIME_WAIT state)")
            print("  3. Try running the simulation again (it will find a different port)")
            sys.exit(1)
        else:
            print(f"\n❌ ERROR: {e}")
            raise
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nIf you continue to have issues, try:")
        print("  1. Close all browser tabs with the simulation")
        print("  2. Close all Python processes: taskkill /F /IM python.exe")
        print("  3. Wait a minute and try again")
        raise

