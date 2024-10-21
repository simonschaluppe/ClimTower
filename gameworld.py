class Space:
    """A space in the tower, represented by a tile"""

    outdoor: bool
    usage: str
    energy_demand: float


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
