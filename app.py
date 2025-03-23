from functools import partial
from deengi import Engine
from deengi.renderables import Tilemap, Tile, Grid

import pygame

import gameworld as gw
import config

config.debug = False
eng = Engine("ClimTOWER", debug=config.debug)
eng.renderer.colors = config.colors

eng.setup_camera(
    rotation=0,
    isometry=1,
    zoom=0.05,
    arrow_rotate=False,
    mousedrag_pan=True,
    mousewheelzoom=True,
)


### create spaces #################################
# district = gw.create_test_district()
from peexcel.utils import excel

xlp = excel.Project("C:/Users/Simon Schneider/Code/peexcel/peexcel/IN_Export.xlsx")
scenario = xlp.scenario()
district = gw.create_district(scenario)


eng.tilemap = Tilemap()

for s in district.spaces:
    if s.outdoor == True:
        continue
    tile = Tile(s.pos, size=(s.size, s.height), color=config.colors[s.usage])
    tile.on_click = partial(print, s)
    eng.tilemap.add(tile)
    eng.add_tooltip(tile, str(s), color=tile.color)


for i, s in enumerate(reversed(district.get_spaces(usage="Roof"))):
    if not isinstance(s.contains, gw.PV):
        continue
    if i % 2 == 0:
        continue
    tile = Tile(
        s.pos,
        size=(2, 3),
        img="assets/img/pv_eastwest.png",
        color=config.colors["PV"],
        use_mask=True,
    )
    tile.on_click = partial(print, s)
    eng.tilemap.add(tile)
    eng.add_tooltip(tile, str(s.contains), color=tile.color)


### add spaces
eng.add_to_layer("main", eng.tilemap)

### background #################################
eng.show_background(config.colors["Background"])
eng.camera.set_game_position((district.xlim // 2, 2))

underground = Tile(
    (-200, -400), size=(district.xlim + 400, 400), color=config.colors["underground"]
)
eng.add_to_layer("background", underground)


grid = Grid(
    xrange=(0, int(district.xlim)),
    yrange=(-3, int(district.ylim + 3)),
    spacing=(10, 3),
    labels=True,
    color=config.colors["Grid"],
)
eng.add_to_layer("main", grid)

eng.input_handler.bind_keypress(pygame.K_d, eng.toggle_debug)
eng.show_debug(lambda: f"screencoords: {pygame.mouse.get_pos()}")
eng.show_debug(lambda: f"gamecoords: {eng.camera.game_coords(pygame.mouse.get_pos())}")

eng.show_debug(lambda: f"FPS: {eng.clock.get_fps():2.1f}")

eng.run()
