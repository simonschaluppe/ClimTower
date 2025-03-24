from math import ceil, floor


class Floor:
    """A horizontal floor beneath a space, represented by a tile"""


class Wall:
    """outdoorwall:bool"""


class FloorInsulation:
    pass


class WallInsulation:
    pass


class Space:
    """A space in the district, represented by a tile"""

    outdoor: bool
    usage: str
    energy_demand: float
    adjacent: tuple

    def __init__(self, pos, size, height=3, usage="None"):
        self.pos = pos  # bottom right corner
        self.size = size  # tiles
        self.height = height  #
        self.usage = usage
        self.energy_demand = self.calculate_energy_demand()
        self.adjacent = [None, None, None, None]
        self.outdoor = False
        self.contains = None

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
        elif self.usage == "other":
            return self.size * 0.07
        else:
            return 0

    @property
    def top(self):
        return self.adjacent[0]

    @property
    def right(self):
        return self.adjacent[1]

    @property
    def bottom(self):
        return self.adjacent[2]

    @property
    def left(self):
        return self.adjacent[3]

    def __repr__(self):
        return f"{self.usage.capitalize()}\n@{self.pos}, {self.height}m"


class Equipment:
    """HVAC equipment such as Heatpumps, Floor Heating, Boreholes, Photovoltaics, SolarThermal, Boilers,
    etc to be placed in non used space."""

    appropriate_location: Wall | WallInsulation | FloorInsulation | Floor | Space
    adjecancy: str


class PVType:
    default = "default"  #
    roof_south = "roof_south"  #
    roof_east_west = "roof_east_west"  #
    roof_pergola = "roof_pergola"  #
    wall_vertical = "wall_vertical"  #
    wall_inclined = "wall_inclined"


class PV:
    def __init__(self, size):
        self.size = size  # in square meters
        self.mount_type = PVType.default

    @classmethod
    def roof_eastwest(cls, size_m2):
        system = cls(size_m2)
        system.mount_type = PVType.roof_east_west
        return system

    def __repr__(self):
        return f"PV Modules: {self.size:.0f}m²"


class District:
    """One or more buildings in a small district."""

    def __init__(self):
        self.tilesize_in_m2 = 16
        self.spaces = []
        self.outdoor_spaces = []
        self.floors = []
        self.walls = []
        self.floor_insulation = []
        self.wall_insulation = []
        self.equipment = []

        self.comfort_rating = 0
        self.emissions = 0
        self.energy_balance = None

    def update_adjacency(self):
        for space in self.spaces:
            for i, adjacent_space in enumerate(self.spaces):
                if (
                    space.pos[0] == adjacent_space.pos[0] + adjacent_space.size
                    and space.pos[1] == adjacent_space.pos[1]
                ):
                    space.adjacent[3] = adjacent_space  # left
                elif (
                    space.pos[0] == adjacent_space.pos[0] - space.size
                    and space.pos[1] == adjacent_space.pos[1]
                ):
                    space.adjacent[1] = adjacent_space  # right
                elif (
                    space.pos[1] == adjacent_space.pos[1] - space.height
                    and space.pos[0] == adjacent_space.pos[0]
                ):
                    space.adjacent[0] = adjacent_space  # top
                elif (
                    space.pos[1] == adjacent_space.pos[1] + adjacent_space.height
                    and space.pos[0] == adjacent_space.pos[0]
                ):
                    space.adjacent[2] = adjacent_space  # bottom

    def create_roof_spaces(self):
        """returns a list of coordinate pairs representing the beginning and ending
        of a building roof"""
        uppermost_floor_spaces = [
            s for s in self.spaces if s.top == None or s.top.outdoor
        ]
        for s in uppermost_floor_spaces:
            x, y = s.pos
            roof_space = Space(pos=(x, y + s.height), size=1, height=3, usage="Roof")
            roof_space.adjacent[2] = s
            s.adjacent[0] = roof_space
            roof_space.outdoor = True
            self.spaces.append(roof_space)
            self.outdoor_spaces.append(roof_space)
        print(self.outdoor_spaces)

    def get_spaces(self, usage=None):
        spaces = []
        for space in self.spaces:
            if usage is None or space.usage != usage:
                continue
            spaces.append(space)
        return spaces


test_space_layout = [
    [("retail_food", 1000), ("residential", 6000)],
    [
        ("retail_food", 1000),
        ("residential", 6000),
    ],
    [("school_prim", 600), ("office", 10000)],
]
test_pv = (PVType.roof_east_west, 1000)


def create_test_district():
    space_layout = test_space_layout
    d = District()
    d.plot_size = 7300
    d.buildings = len(space_layout)  # Number of buildings based on space_layout
    d.storeys = 7
    d.storey_height = 3
    d.tilesize_in_m2 = 60
    d.xlim = d.plot_size / d.tilesize_in_m2
    d.ylim = d.storeys * d.storey_height

    # Calculate tile properties based on overall district settings
    d.nfa = sum(area for building in space_layout for _, area in building)

    # Create spaces for each building in space_layout
    add_spaces(space_layout, d)

    d.update_adjacency()
    d.create_roof_spaces()

    add_test_pv(d)

    return d


def add_spaces(space_layout, district):
    tiles_p_building = round(
        district.nfa / district.tilesize_in_m2 / district.buildings / district.storeys
    )
    gap = round((district.xlim - (tiles_p_building * district.buildings)) / 4)
    for b, building in enumerate(space_layout):
        xb = gap + (b) * (tiles_p_building + gap)

        # Flatten the building layout into an iterator
        usage_iterator = iter(building)
        current_usage, remaining_area = next(usage_iterator, (None, 0))

        for s in range(ceil(district.storeys)):
            y = 0 + s * district.storey_height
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
                space = Space(
                    pos=(x + xb, y),
                    size=1,
                    height=district.storey_height,
                    usage=current_usage,
                )
                district.spaces.append(space)

                # Subtract space size from remaining area of current usage
                remaining_area -= space.size * district.tilesize_in_m2


def add_test_pv(district: District):
    mount_type, size_m2 = test_pv
    available_roof = district.get_spaces(usage="Roof")
    for i in range(size_m2 // district.tilesize_in_m2):
        if len(available_roof) == 0:
            break
        roof_space = available_roof.pop()
        pv = PV.roof_eastwest(district.tilesize_in_m2)
        pv.mount_type = mount_type
        district.equipment.append(pv)
        roof_space.contains = pv
        print(f"Added {mount_type} PV, {size_m2} m²")


def create_layout(district, floor_usage):
    layout = [[] for _ in range(district.buildings)]
    for usage_type, area in floor_usage.items():
        for i in range(district.buildings):
            layout[i].append((usage_type, area / district.buildings))
    return layout


def create_district(xlscenario):
    d = District()
    i = xlscenario["inputs"]
    d.name = xlscenario["name"] + " " + i.get("Variante / Scenario", "")

    d.nfa = i.get("NFA_total")
    d.plot_size = i.get("Grundstücksfläche")
    d.storeys = i.get("Anzahl Geschoße", 1)
    print(d.storeys, d.tilesize_in_m2, d.nfa)
    d.buildings = i.get("Anzahl Baukörper", 1)

    print(d.buildings)
    d.storey_height = i.get("rh_avg") + i.get("Höhe Geschoßdecken")
    d.xlim = d.plot_size / d.tilesize_in_m2
    d.ylim = d.storeys * d.storey_height

    floor_usage = {
        "residential": i.get("NFA_residential", 0),
        "office": i.get("NFA_office", 0),
        "school_prim": i.get("NFA_schoolprim", 0),
        "school_sec": i.get("NFA_schoolsec", 0),
        "retail_food": i.get("NFA_retailfood", 0),
        "retail_other": i.get("NFA_retailother", 0),
        "other": i.get("NFA_other"),
    }
    space_layout = create_layout(d, floor_usage)

    add_spaces(space_layout, d)

    d.inputs = i
    return d


if __name__ == "__main__":
    district = create_test_district()
    from peexcel.utils import excel

    xlp = excel.Project("C:/Users/Simon Schneider/Code/peexcel/peexcel/IN_Export.xlsx")
    scenario = xlp.scenario()

    d = create_district(scenario)
