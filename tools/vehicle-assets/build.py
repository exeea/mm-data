"""Build the vehicles, machines (machines.py) and site props (sites.py) with python build.py model [name ...].

The material projects live under tools/materials/structures/vehicles. Projected details are drawn
by MegaMek in those UVs and all source maps are unmodified provider originals.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from photo_shell import BOARD, carried
from car_body import CARS, TRIANGLE_BUDGETS, Car
from glb_geometry import write_glb
import machines
import sites

CAR_PRESETS = [["Silver", "#b8b8b8"], ["Gray", "#707070"], ["White", "#d1d1d1"], ["Blue", "#142ba6"], ["Steel", "#546985"], ["Azure", "#245c99"],
               ["Orange", "#996121"], ["Olive", "#7a701a"], ["Yellow", "#b8b014"], ["Teal", "#248f8a"], ["Pink", "#7a3d5c"], ["Purple", "#8f2482"],
               ["Green", "#14ab1a"], ["Red", "#a6140a"], ["Maroon", "#54120f"], ["Mustard", "#806b1a"], ["Turquoise", "#267380"],
               ["Magenta", "#8f2159"], ["Ochre", "#73612e"]]
CAR_PAINT = (0xa6/255, 0x14/255, 0x0a/255)  # Red, the Paint slot's own colour.


# -- Cars -------------------------------------------------------------------------------------------

def car(name):
    return lambda lod: Car(name, lod, CAR_PAINT)


PAINT_SLOT = {'name': 'Paint', 'colour': '#a6140a', 'presets': CAR_PRESETS}

# name: (builder, folder, levels, near triangle limit, colour slot)
VEHICLES = {'straddle-carrier': (machines.straddle_carrier, 'scenery/seaport/yard', 3, 9000, None),
            'reach-stacker': (machines.reach_stacker, 'scenery/seaport/yard', 3, 9000, None),
            'yard-truck': (machines.yard_truck, 'scenery/seaport/yard', 3, 9000, None),
            'quay-crane': (machines.quay_crane, 'scenery/seaport/yard', 3, 10000, None),
            'crane-boom': (machines.crane_boom, 'scenery/seaport/yard', 3, 5000, None),
            'yard-gantry': (machines.yard_gantry(0), 'scenery/seaport/yard', 3, 7000, None),
            'yard-gantry-tall': (machines.yard_gantry(18), 'scenery/seaport/yard', 3, 7000, None),
            'bulldozer': (machines.bulldozer, 'scenery/construction', 3, 9000, None),
            'crawler-crane': (machines.crawler_crane, 'scenery/construction', 3, 9000, None),
            'concrete-pipe': (sites.concrete_pipe, 'scenery/construction', 4, 900, None),
            'debris-1': (sites.debris(1, (-8.82, -5.74, -.35), (8.63, 5.78, 2.29)), 'scenery/construction', 3, 2500, None),
            'debris-3': (sites.debris(3, (-8.56, -4.62, -.35), (8.73, 5.56, 2.38)), 'scenery/construction', 4, 2500, None),
            'site-excavation': (sites.site_excavation, 'scenery/construction', 3, 10000, None),
            'orbital-gun': (sites.orbital_gun, 'scenery/military', 3, 9000, None),
            'mobile-tracks': (machines.mobile_tracks, 'scenery/military', 3, 9000, None),
            'mobile-jets': (machines.mobile_jets, 'scenery/military', 3, 5000, None),
            'dragon-tooth': (sites.dragon_tooth, 'rough', 3, 150, None),
            'arm': (sites.salvage_arm, 'salvage', 3, 3000, None),
            'leg': (sites.salvage_leg, 'salvage', 3, 3000, None),
            **{name: (car(name), 'scenery/vehicles', len(TRIANGLE_BUDGETS), TRIANGLE_BUDGETS[0], PAINT_SLOT)
               for name in CARS}}


def model(name):
    builder, folder, count, limit, own = VEHICLES[name]
    depth = '../'*len(folder.split('/'))
    levels, triangles, slots = {}, [], []
    for lod in range(count):
        shell = builder(lod)
        triangles.append(shell.triangles())
        level = shell.level(name, lod, depth)
        meshes, parts, materials, slots = carried(name, lod)
        level['meshes'] += meshes
        level['nodes'][0]['parts'] += parts
        level['materials'] += materials
        levels[lod] = level
    assert triangles[0] <= limit and triangles == sorted(triangles, reverse=True), (name, triangles)
    out = Path(sys.argv[sys.argv.index('--out')+1])/folder if '--out' in sys.argv else BOARD/folder
    out.mkdir(parents=True, exist_ok=True)
    slots = [own] if own else slots
    write_glb(out/(name+'.glb'), levels=levels, **({'extras': {'mmColourSlots': slots}} if slots else {}))
    print('RESULT', name, 'triangles', *triangles)


if __name__ == '__main__':
    if sys.argv[1:2] != ['model']:
        raise SystemExit('Usage: python build.py model [name ...] [--out path]')
    names = sys.argv[2:sys.argv.index('--out')] if '--out' in sys.argv else sys.argv[2:]
    for vehicle in names or VEHICLES:
        model(vehicle)
