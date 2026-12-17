from creation import Material
from creation import Recipe
from creation import Machine
from creation import Inventory
from creation import Transport

class Sim:
    def __init__(self, time_naught=None, time_step=None, materials=None, machines=None, recipes=None):
        self.materials = materials or []
        self.machines = machines or []
        self.recipes = recipes or []

        self.itime = time_naught if time_naught is not None else 0
        self.dt = time_step if time_step is not None else 1
        self.time = self.itime

        """We have to do all of the simulation/user control stuff here"""
        self.speed = 100.0  # simulation speed, in ms. 
        self.paused = False # so that we don't have this running forever and the player can pause to make a decision

    def update_state(self):
        for machine in self.machines:
            machine.process()  # Process the machine for the current time step
            if not machine.busy:
                for recipe in machine.recipes:
                    if all(machine.inventory.get(material) >= amount for material, amount in recipe.inputs.items()):
                        machine.start_processing(recipe)
            machine.state_window.append(machine.update_state())

    def add(self, material=None, machine=None, recipe=None):
        self.materials.append(material)
        self.machines.append(machine)
        self.recipes.append(recipe)

    def find_bottleneck(self):
        # Identify the bottleneck machine in the simulation
        bottleneck_machine = None
        min_throughput = float('inf')

        for machine in self.machines:
            throughput = machine.return_throughput()
            if throughput < min_throughput:
                min_throughput = throughput
                bottleneck_machine = machine

        return bottleneck_machine

    def step(self):
        # Perform a single step of the simulation
        self.update_state()
        self.time += self.dt
        self.sleep(self.speed / 1000.0)  # Convert speed from ms to seconds

        # when we implement stochastic events, these should go here I think

    def run(self, steps):
        # Run the simulation for a specified number of steps
        for t in range(steps):
            self.step()

    #TODO: implement a way to have the user control the simulation speed, pause, and resume the simulation. This could be done through a simple command-line interface or a graphical user interface.
    
            

sim = Sim()
iron_ore = Material("Iron_ore")
iron_ingot = Material("Iron_ingot")
gear = Material("Gear")
robot = Material("Robot")

smelter = Machine("Smelter")
gear_cutter = Machine("Gear_cutter")
robot_maker = Machine("Robot_maker")

smelter_gear = Transport(source=smelter, destination=gear_cutter, capacity=1, speed = 2)
gear_robot = Transport(source=gear_cutter, destination=robot_maker, capacity=1, speed = 5)

smelter.add_transport(smelter_gear)
gear_cutter.add_transport(gear_robot)

iron_ingot_recipe = Recipe("Iron_ingot", inputs={iron_ore: 1}, outputs={iron_ingot: 1}, process_time=5)
gear_recipe = Recipe("Gear", inputs={iron_ingot: 2}, outputs={gear: 1}, process_time=10)
robot_recipe = Recipe("Robot", inputs={gear: 5}, outputs={robot: 1}, process_time=20)


sim.add(material=iron_ore, machine=smelter, recipe=iron_ingot_recipe)
sim.add(material=iron_ingot, machine=gear_cutter, recipe=gear_recipe)
sim.add(material=gear, machine=robot_maker, recipe=robot_recipe)


sim.machines[0].add_recipe(iron_ingot_recipe)  # Add the Iron_ingot recipe to the Smelter
sim.machines[0].add_material(iron_ore, 100)  # Add some Iron_ore to the Smelter's inventory
sim.machines[0].check_inventory()  # Check the inventory of the Smelter

sim.machines[1].add_recipe(gear_recipe)  # Add the Gear recipe to the Gear_cutter
sim.machines[2].add_recipe(robot_recipe)  # Add the Robot recipe to the Robot_maker

sim.machines[2].add_material(gear, 10)  # Add some Gear to the Robot_maker's inventory


initial_inventory = {
    material.name: amount
    for material, amount in sim.machines[0].input_buffer.items.items()
}
print(f"Initial inventory of {sim.machines[0].name}: {initial_inventory}")
sim.machines[0].start_processing(sim.machines[0].recipes[0])  # Start processing the Iron_ingot recipe in the Smelter
sim.run(steps=150)
for machine in sim.machines:
    inventory = {material.name: amount for material, amount in machine.inventory.items.items()}
    print(f"Final inventory of {machine.name}: {inventory}")
    print(f"Output history of {machine.name}: {machine.output_list}")
    print(f"Throughput of {machine.name}: {machine.return_throughput()}")
    print(f"utilization of {machine.name}: {machine.return_utilization()}")
    print(f"bottleneck of factory: {sim.find_bottleneck().name if sim.find_bottleneck() else 'None'}")