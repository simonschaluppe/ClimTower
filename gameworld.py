from regex import D


class Space:
    """A space in the district, represented by a tile"""

    outdoor: bool
    usage: str
    energy_demand: float

    def __init__(self, pos, size, height=3, usage="general"):
        self.pos = pos  # bottom right corner
        self.size = size  # tiles
        self.height = height  #
        self.usage = usage
        self.energy_demand = self.calculate_energy_demand()

    def calculate_energy_demand(self):
        if self.usage == "general":
            return self.size * 0.01
        elif self.usage == "residential":
            return self.size * 0.02
        elif self.usage == "commercial":
            return self.size * 0.03
        elif self.usage == "school_prim":
            return self.size * 0.04
        elif self.usage == "school_sec":
            return self.size * 0.05
        elif self.usage == "retail_food":
            return self.size * 0.06
        elif self.usage == "retail_other":
            return self.size * 0.07
        else:
            return 0

    def __repr__(self):
        return f"Space(pos={self.pos}, size={self.size}, height={self.height}, usage='{self.usage}')"


class Floor:
    """A horizontal floor beneath a space, represented by a tile"""


class Wall:
    """outdoorwall:bool"""


class FloorInsulation:
    pass


class WallInsulation:
    pass


class Equipment:
    """HVAC equipment such as Heatpumps, Floor Heating, Boreholes, Photovoltaics, SolarThermal, Boilers,
    etc to be placed in non used space."""

    appropriate_location: Wall | WallInsulation | FloorInsulation | Floor | Space
    adjecancy: str


class District:
    """One or more buildings in a small district."""

    def __init__(self):
        self.tilesize_in_m2 = 10
        self.spaces = []
        self.floors = []
        self.walls = []
        self.floor_insulation = []
        self.wall_insulation = []
        self.equipment = []

        self.comfort_rating = 0
        self.emissions = 0
        self.energy_balance = None


test_space_layout = [
    [("retail_food", 1000), ("residential", 6000)],
    [
        ("retail_food", 1000),
        ("residential", 6000),
    ],
    [("school_prim", 600), ("office", 10000)],
]


def create_test_district():
    space_layout = test_space_layout
    district = District()
    district.plot_size = 7300
    buildings = len(space_layout)  # Number of buildings based on space_layout
    storeys = 7
    storey_height = 3
    meter_per_tile = 60  # meter per tile
    district.xlim = district.plot_size / meter_per_tile
    district.ylim = storeys * storey_height

    # Calculate tile properties based on overall district settings
    district.nfa = sum(area for building in space_layout for _, area in building)
    tiles_p_building = round(district.nfa / meter_per_tile / buildings / storeys)
    gap = round((district.xlim - (tiles_p_building * buildings)) / 4)

    # Create spaces for each building in space_layout
    for b, building in enumerate(space_layout):
        xb = gap + (b) * (tiles_p_building + gap)

        # Flatten the building layout into an iterator
        usage_iterator = iter(building)
        current_usage, remaining_area = next(usage_iterator, (None, 0))

        for s in range(storeys):
            y = 0 + s * storey_height
            for x in range(tiles_p_building):
                # Move to the next usage type when the current area is exhausted
                while current_usage and remaining_area <= 0:
                    try:
                        current_usage, remaining_area = next(usage_iterator)
                    except StopIteration:
                        current_usage = None  # Exhausted all usages for this building
                        break

                if current_usage is None:
                    continue

                # Create a space with the current usage type
                s = Space(
                    pos=(x + xb, y),
                    size=1,
                    height=storey_height,
                    usage=current_usage,
                )
                district.spaces.append(s)

                # Subtract space size from remaining area of current usage
                remaining_area -= s.size * meter_per_tile

    return district
