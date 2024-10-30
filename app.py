from functools import partial
from deengi import Engine
from deengi.renderables import Tilemap, Tile, Grid

import pygame

import gameworld as gw
import config

config.debug = False
eng = Engine("ClimTOWER", debug=config.debug)
eng.renderer.colors = config.colors

eng.setup_camera(rotation=0, isometry=1, zoom=5, arrow_rotate=False, mousedrag_pan=True)

### create spaces #################################
eng.tilemap = Tilemap()
district = gw.create_test_district()
for s in district.spaces:
    tile = Tile(s.pos, size=(s.size, s.height), color=config.colors[s.usage])
    tile.on_click = partial(print, s)
    eng.tilemap.add(tile)
    eng.add_tooltip(tile, str(s), color=config.colors[s.usage])

### background #################################
eng.show_background(config.colors["Background"])
eng.camera.set_game_position((district.xlim // 2, 2))
underground = Tile(
    (-200, -400), size=(district.xlim + 400, 400), color=config.colors["underground"]
)
eng.add_to_layer("background", underground)

### add spaces
eng.add_to_layer("main", eng.tilemap)

grid = Grid(
    xrange=(0, int(district.xlim)),
    yrange=(-3, int(district.ylim + 3)),
    spacing=3,
    labels=True,
    color=config.colors["Grid"],
)
eng.add_to_layer("main", grid)


eng.show_debug(callback=lambda: f"screencoords: {pygame.mouse.get_pos()}")
eng.show_debug(
    callback=lambda: f"gamecoords: {eng.camera.game_coords(pygame.mouse.get_pos())}"
)

eng.run()
