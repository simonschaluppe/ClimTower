from functools import partial
import logging
from deengi import Engine
from deengi.renderables import Tilemap, Tile, Grid

import pygame

import gameworld as gw
import config


logging.basicConfig(level=logging.DEBUG)

config.debug = True


eng = Engine("ClimTOWER", debug=config.debug, screen_size=(1000, 300))
eng.renderer.colors = config.colors

eng.setup_camera(
    rotation=0,
    isometry=1,
    zoom=0.03,
    arrow_rotate=False,
    mousedrag_pan=True,
    mousewheelzoom=True,
)

### create spaces #################################


def create_tilemap(eng, d):
    tm = Tilemap()
    for s in d.spaces:
        x, y = s.pos
        h = d.storey_height
        color = config.colors["Floor"]
        if s.usage == "Roof":
            color = (100, 0, 0)
            y += h
            h += 0.2
        floor = Tile(
            (x, y - h),
            (s.size, h),
            color=color,
            name="Floor",
        )
        tm.add(floor)

        if s.outdoor == True:
            continue
        tile = Tile(s.pos, size=(s.size, s.height), color=config.colors[s.usage])
        tile.on_click = partial(logging.debug, s)
        tm.add(tile)
        eng.add_tooltip(tile, str(s), color=tile.color)

    for i, s in enumerate(reversed(d.get_spaces(usage="Roof"))):
        if not isinstance(s.contains, gw.PV):
            continue
        if i % 2 == 0:
            continue
        tile = Tile(
            s.pos,
            size=(2, 3),
            img="assets/img/pv_eastwest.png",
            color=config.colors["PV"],
            use_mask=False,
            colorkey=(255, 0, 255),
        )
        tile.on_click = partial(print, s)
        tm.add(tile)
        eng.add_tooltip(tile, str(s.contains), color=tile.color)

    return tm


def load_tilemap(eng, tilemap):
    logging.info(f"loading {tilemap=}")
    eng.clear("main")
    eng.add_to_layer("main", tilemap)


# district = gw.create_test_district()
from peexcel.utils import excel

xlp = excel.Project(config.project_path)
logging.debug(xlp)
districts = [gw.create_district(scen, depth=15) for scen in xlp.scenarios.values()]


tilemaps = []
assert len(districts) < 10
for i, d in enumerate(districts):
    tm = create_tilemap(eng, d)
    logging.debug(f"[{i}] tilemap id={id(tm)} with {len(tm.members)} tiles")
    tilemaps.append(tm)
    eng.show_debug(f"[{i+1}] {d.name}")
    handler = partial(load_tilemap, eng, tm)
    eng.bind_key(str(i + 1), handler)


dstart = districts[0]
# load_tilemap(eng, tilemaps[0])


### background #################################
def create_surrounding(eng, district):
    eng.show_background(config.colors["Background"])
    eng.camera.set_game_position((district.xlim // 2, 2))

    underground = Tile(
        (-200, -400),
        size=(district.xlim + 400, 400),
        color=config.colors["underground"],
    )
    eng.add_to_layer("background", underground)


create_surrounding(eng, dstart)


grid = Grid(
    xrange=(0, int(dstart.xlim)),
    yrange=(-3, int(dstart.ylim + 3)),
    spacing=(10, 3),
    labels=True,
    color=config.colors["Grid"],
)
eng.add_to_layer("overlay", grid)

eng.input_handler.bind_keypress(pygame.K_d, eng.toggle_debug)
eng.input_handler.bind_keypress(pygame.K_c, partial(eng.clear_layer, "main"))
# eng.show_debug(lambda: f"screencoords: {pygame.mouse.get_pos()}")
# eng.show_debug(lambda: f"gamecoords: {eng.camera.game_coords(pygame.mouse.get_pos())}")

eng.show_debug(lambda: f"FPS: {eng.clock.get_fps():2.1f}")

logging.info(eng.layers.get("main"))

eng.run()
