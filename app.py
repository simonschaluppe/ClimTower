from functools import partial
from deengi import Engine, Tilemap, Tile
import pygame

import gameworld as gw
import config

config.debug = True
eng = Engine("ClimTOWER", debug=config.debug)
eng.renderer.colors = config.colors

eng.setup_camera(rotation=0, isometry=1, zoom=5, arrow_rotate=False, mousedrag_pan=True)


eng.tilemap = Tilemap()
district = gw.create_test_district()
for s in district.spaces:
    t = Tile(s.pos, size=(s.size, s.height), color=config.colors[s.usage])
    t.on_click = partial(print, s)
    eng.tilemap.add(t)

    # eng.input_handler.register_clickable(t, t.on_click)
    eng.input_handler.register_hover(t, partial(print, s))

eng.camera.set_game_position((district.xlim // 2, 2))


eng.show_background()

eng.show_tilemap()

eng.show_grid(
    xrange=(0, int(district.xlim)),
    yrange=(-3, int(district.ylim + 3)),
    spacing=3,
    labels=True,
    color=config.colors["Grid"],
)

eng.show_debug(callback=lambda: f"screencoords: {pygame.mouse.get_pos()}")
eng.show_debug(
    callback=lambda: f"gamecoords: {eng.camera.game_coords(pygame.mouse.get_pos())}"
)

eng.run()
