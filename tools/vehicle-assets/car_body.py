"""Road cars. Editable Blender Bézier profiles sampled at three board detail levels; the fourth, a
few pixels long, is a plain hull through the profile's knots.

Each station holds the spine's (y, z) and the outboard rail's (x, y, z). The five cubic
segments share knots at the cowl, roof header, roof end and base of the rear glass.
Panels keep the original body projections. Glazing, brightwork and tyres are separate
surfaces so that changing the Paint slot never changes them.
"""
from bisect import bisect_right
from math import cos, pi, sin, sqrt, tau

from glb_geometry import display, linear
from photo_shell import Sheet, Shell, TREAD, WHITE
from unit_model_geometry import add, cross, mul, normal, sub


TRIANGLE_BUDGETS = (8300, 1500, 320, 60)

CARS = {
    'car': dict(length=9.3, width=1.7843023255813955, sill=0.43960084033613445,
        wheels=[(-2.828098739495798, 0.731303293376174), (2.79390756302521, 0.7177273850716757)],
        side=(952, 322), plan=(946, 417), front=(412, 322, 206.0), rear=(408, 321, 203.0), peak=322),
    'car-hatchback': dict(length=8.4, width=1.856890848952591, sill=0.4768558951965066,
        wheels=[(-2.61353711790393, 0.7614219432314411), (2.911572052401747, 0.747451555676856)],
        side=(916, 409), plan=(907, 474), front=(475, 407, 237.0), rear=(477, 409, 238.0), peak=409),
    'car-wagon': dict(length=9.5, width=1.7497544204322202, sill=0.4655984919886899,
        wheels=[(-2.963713477851084, 0.7345075400565505), (2.8204524033930256, 0.7345075400565505)],
        side=(1061, 373), plan=(1018, 435), front=(436, 368, 217.0), rear=(425, 367, 213.5), peak=373),
    'car-minivan': dict(length=9.6, width=1.823030303030303, sill=0.4337349397590361,
        wheels=[(-3.16144578313253, 0.7906449326718639), (2.959036144578313, 0.7906449326718639)],
        side=(996, 429), plan=(990, 446), front=(443, 430, 223.0), rear=(434, 432, 219.0), peak=429),
}

PROFILES = {
    'car': [
        (-4.53, 1.52, 1.52, -4.06, 1.54), (-4.03, 1.82, 1.64, -3.7, 1.79),
        (-2.87, 1.96, 1.63, -2.61, 1.89), (-2.06, 2.01, 1.63, -1.8, 1.92),
        (-1.47, 2.37, 1.51, -1.24, 2.25), (-0.83, 2.77, 1.4, -0.58, 2.63),
        (-0.35, 2.93, 1.29, -0.1, 2.78), (0.23, 3.1182, 1.24, 0.48, 2.975),
        (1.05, 3.1182, 1.26, 1.2, 2.97), (1.99, 2.98, 1.3, 1.92, 2.81),
        (2.59, 2.87, 1.36, 2.47, 2.68), (3.1, 2.49, 1.54, 2.97, 2.34),
        (3.6, 2.22, 1.62, 3.33, 2.12), (3.99, 2.18, 1.61, 3.61, 2.12),
        (4.34, 2.16, 1.58, 3.9, 2.1), (4.54, 2.11, 1.53, 4.14, 2.03),
    ],
    'car-hatchback': [
        (-4.09, 1.86, 1.58, -3.69, 1.84), (-3.85, 2.05, 1.7, -3.32, 2.03),
        (-3.28, 2.19, 1.72, -2.66, 2.1), (-2.39, 2.25, 1.71, -2.12, 2.14),
        (-1.86, 2.76, 1.57, -1.58, 2.62), (-1.27, 3.2, 1.46, -0.93, 3.07),
        (-0.63, 3.44, 1.35, -0.35, 3.25), (0.07, 3.7224, 1.29, 0.34, 3.47),
        (1.52, 3.7124, 1.34, 1.82, 3.5), (2.81, 3.54, 1.39, 2.7, 3.35),
        (3.28, 3.25, 1.45, 3.06, 3.11), (3.62, 2.82, 1.55, 3.4, 2.65),
        (3.89, 2.55, 1.62, 3.55, 2.44), (3.94, 2.53, 1.61, 3.59, 2.42),
        (4.02, 2.5, 1.59, 3.64, 2.39), (4.1, 2.44, 1.55, 3.73, 2.34),
    ],
    'car-wagon': [
        (-4.64, 1.68, 1.51, -4.18, 1.64), (-4.11, 1.94, 1.63, -3.74, 1.87),
        (-3.0, 2.0, 1.6, -2.72, 1.92), (-2.17, 2.07, 1.6, -1.89, 1.97),
        (-1.51, 2.47, 1.49, -1.31, 2.35), (-0.94, 2.88, 1.38, -0.69, 2.74),
        (-0.38, 3.08, 1.25, -0.13, 2.91), (0.23, 3.3558, 1.2, 0.5, 3.12),
        (2.26, 3.2728, 1.25, 2.32, 3.04), (3.37, 3.14, 1.28, 3.3, 2.98),
        (3.8, 2.91, 1.36, 3.7, 2.75), (4.04, 2.5, 1.52, 3.91, 2.38),
        (4.35, 2.26, 1.6, 4.03, 2.17), (4.44, 2.25, 1.59, 4.11, 2.16),
        (4.56, 2.24, 1.54, 4.17, 2.13), (4.65, 2.19, 1.48, 4.26, 2.07),
    ],
    'car-minivan': [
        (-4.67, 1.95, 1.56, -4.3, 1.89), (-4.21, 2.24, 1.65, -4.02, 2.13),
        (-3.69, 2.38, 1.68, -3.38, 2.25), (-3.15, 2.45, 1.68, -2.84, 2.3),
        (-2.46, 3.02, 1.57, -2.23, 2.84), (-1.89, 3.59, 1.48, -1.67, 3.41),
        (-1.3, 3.83, 1.4, -1.08, 3.65), (-0.68, 4.0822, 1.35, -0.43, 3.92),
        (2.91, 4.0922, 1.39, 2.8, 3.93), (3.95, 3.94, 1.42, 3.85, 3.78),
        (4.3, 3.76, 1.46, 4.11, 3.58), (4.4, 2.88, 1.57, 4.17, 2.77),
        (4.51, 2.58, 1.63, 4.22, 2.46), (4.57, 2.57, 1.62, 4.25, 2.44),
        (4.64, 2.56, 1.59, 4.32, 2.42), (4.72, 2.52, 1.57, 4.35, 2.38),
    ],
}

ALLOY = 'structures/vehicles/car-wheel'
STEEL = 'structures/common/matte-steel'
PANE = 'structures/vehicles/car-glass#glass'
FELT = 'structures/common/roofing-felt'
SEAL = (STEEL, (.075, .082, .09))
BLACK = (STEEL, (.15, .16, .17))
BRIGHT = (ALLOY, WHITE)
GLASS = (PANE, WHITE)
PRIVACY = (PANE, (.72, .82, .88))
LENS = ('structures/vehicles/car-reflector', WHITE)
SMOKED = ('structures/common/reflective-glass', (.95, .60, .59))
RUBY = (SMOKED[0], (1., .12, .10))  # The tail lamps' glass: dark and deep beside any paint, a red one too.
GLOW = (STEEL, (.64, .04, .025))  # The reflectors in it.


def projection(car):
    w, h = car['side']
    pw, ph = car['plan']
    fw, fh, fx = car['front']
    bw, bh, bx = car['rear']
    scale = car['length']/w
    roof = car['peak']*scale
    plan = car['length']/pw
    return Sheet('car', {
        'side': {'box': (0, 0, w, h), 'rect': (0, 0, .70, .44),
                 'map': lambda x, y, z: (w/2+y/scale, h-z/scale)},
        'front': {'box': (0, 0, fw, fh), 'rect': (.70, 0, 1, .44),
                  'map': lambda x, y, z: (fx+x/(roof/fh), fh-z/(roof/fh))},
        'top': {'box': (0, 0, pw, ph), 'rect': (0, .44, .70, 1),
                'map': lambda x, y, z: (pw/2+y/plan, ph/2+x/plan)},
        'rear': {'box': (0, 0, bw, bh), 'rect': (.70, .44, 1, 1),
                 'map': lambda x, y, z: (bx-x/(roof/bh), bh-z/(roof/bh))}})


def interpolate(a, b, t):
    return add(a, mul(sub(b, a), t))


class Car(Shell):
    def __init__(self, name, lod, paint):
        spec = CARS[name]
        super().__init__(projection(spec), paint)
        self.body = (self.sheet.key, paint)
        self.controls = PROFILES[name]
        self.half = spec['width']
        self.end = spec['length']/2
        self.sill = spec['sill']
        self.axles = spec['wheels']
        self.van = name == 'car-minivan'
        self.wagon = name == 'car-wagon'
        self.hatch = name == 'car-hatchback'
        self.near = lod == 0
        self.far = lod == 2
        self.lod = lod
        self.posts = {'car': (.58,), 'car-wagon': (.34, 2.45), 'car-hatchback': (.28,),
                      'car-minivan': (-.32, 2.36)}[name]
        if lod == 3:
            self.hull()
            return
        self.top()
        if self.near:
            self.interior()
        for side in (-1, 1):
            self.flank(side)
            self.fascia(side)
            for y, radius in self.axles:
                self.tyre(side, y, radius)

    def hull(self):
        """The car at a few pixels: its roof line in flat panes, its flanks, dark glass and wheels."""
        knots = [self.controls[i] for i in range(0, 16, 3)]
        rails = [(x, y, (z+high)/2) for _, high, x, y, z in knots]
        middle = (0, 0, self.controls[8][1]/2)

        def pane(view, corners, dark=False):
            if dark:
                centre = [sum(c[i] for c in corners)/len(corners) for i in range(3)]
                facing = cross(sub(corners[1], corners[0]), sub(corners[2], corners[0]))
                outward = sum(n*(c-m) for n, c, m in zip(facing, centre, middle)) > 0
                self.flat(SMOKED[0] if dark == 'glass' else STEEL, corners if outward else corners[::-1], SMOKED[1] if dark == 'glass' else (.10, .10, .11))
            else:
                self.project(view, corners, middle)

        for part, (a, b) in enumerate(zip(rails, rails[1:])):
            pane('top', [a, (-a[0], *a[1:]), (-b[0], *b[1:]), b], 'glass' if part in (1, 3) else False)
        for y, (x, _, z), view in ((-self.end, rails[0], 'front'), (self.end, rails[-1], 'rear')):
            pane(view, [(-self.half*.9, y, self.sill), (self.half*.9, y, self.sill), (x, y, z), (-x, y, z)])
        for side in (-1, 1):
            at = [(side*x, y, z) for x, y, z in rails]
            foot = [(side*self.half, y, self.sill) for y in (-self.end*.97, self.end*.97)]
            pane('side', [foot[0], foot[1], at[5], at[4], at[1], at[0]])
            pane('side', [at[1], at[4], at[3], at[2]], 'glass')
            for y, radius in self.axles:
                x = side*(self.half+.01)
                pane('side', [(x, y-radius, 0), (x, y+radius, 0), (x, y+radius*.8, radius*1.8), (x, y-radius*.8, radius*1.8)], 'tyre')

    def grid(self, rows, finish, *, reverse=False, view='side', uv=None, closed=False, occlusion=None,
             round_ends=False):
        """One patch of the loft. Share normals across material breaks and wrap the tread seam."""
        end = len(rows[0])-1
        last = len(rows)-1
        mapping = self.sheet.views[view]['map']
        slots = {}

        def corner(row, col):
            key = row, col, style
            if key not in slots:
                p = rows[row][col]
                left, right = (col-1) % end, (col+1) % end
                if not closed:
                    left, right = max(0, col-1), min(end, col+1)
                u = sub(rows[row][right], rows[row][left])
                if round_ends and col in (0, end):
                    # The end cap and the side meet with a common longitudinal
                    # tangent, even though their UVs come from different views.
                    tangent = 1 if view == 'side' or (col == end) == (view == 'front') else -1
                    u = (0., tangent, 0.)
                v = sub(rows[min(row+1, last)][col], rows[max(row-1, 0)][col])
                n = normal(cross(v, u) if reverse else cross(u, v))
                tex = uv(row, col) if uv else self.sheet.uv(view, *mapping(*p))
                slots[key] = len(vertices)//12
                rgb = colour if occlusion is None else [display(linear(c)*occlusion[row]) for c in colour]
                vertices.extend((*p, *n, *rgb, 1., *tex))
            return slots[key]

        for j in range(last):
            for i in range(end):
                style = finish(j, i) if callable(finish) else finish
                if style is None:
                    continue
                material, colour = style
                vertices, indices = self.parts.setdefault(material, ([], []))
                a, b = corner(j, i), corner(j, i+1)
                c, d = corner(j+1, i+1), corner(j+1, i)
                indices.extend((a, d, b, b, d, c) if reverse else (a, b, d, b, c, d))

    def section(self, part, t):
        a, b, c, d = self.controls[3*part:3*part+4]
        s = 1-t
        return tuple(x*s**3 + 3*y*t*s*s + 3*z*t*t*s + w*t**3 for x, y, z, w in zip(a, b, c, d))

    @staticmethod
    def crown(section, u):
        y, z, x, edge, low = section
        return x*u, y+(edge-y)*abs(u)**3, z+(low-z)*(.45*u*u+.55*u**6)

    def skin(self, part, t, u, lift=0.):
        """Swept bonnet flutes, rain channels and the transverse roof arch."""
        radius = abs(u)
        if part == 0:
            u *= 1-.27*(1-t)*(1-radius**4)
            if self.near:
                lift += sin(pi*t)*(.055*max(0., 1-abs(radius-.58)/.19) - .018*(1-radius))
        if part == 2 and self.van and self.near:
            lift -= .026*sin(pi*t)*(1-radius)*(.5+.5*cos(radius*21))
        section = self.section(part, t)
        x, y, z = self.crown(section, u)
        if part in (0, 4):
            bend = 1-t if part == 0 else t
            y += (section[3]-section[0])*bend*(1-sqrt(1-u**4)-abs(u)**3)
        return x, y, z+lift

    def cabin(self, t, height):
        """Blend the two sloping posts with the roof and the gently bowed belt line."""
        front = self.section(1, height)[2:]
        rear = self.section(3, 1-height)[2:]
        roof = self.section(2, t)[2:]
        chord = interpolate(self.controls[6][2:], self.controls[9][2:], t)
        bow = t*(1-t)*(1-height)
        return add(add(interpolate(front, rear, t), mul(sub(roof, chord), height)),
                   ((.08+1.04*height)*bow, 0., -.12*bow))

    def window(self, height):
        """The side glass narrows under the roof. Keep the centre posts almost upright."""
        start = self.section(1, height)[3]
        end = self.section(3, 1-height)[3]
        span = end-start
        if self.far:
            return [0., .18 if self.wagon else .09, .80 if self.wagon else .90, 1.], [self.body, SMOKED, self.body]
        inset = .1 if self.near and (height < .1 or height > .85) else 0
        front = (.20+inset)/span
        back = 1-(.26+inset+(.14 if self.hatch else 0))/span
        cuts, faces = [0., front], [self.body]
        if self.near:
            cuts.append(front+.046/span)
            faces.append(SEAL)
        for post in self.posts:
            center = (post+.095*height-start)/span
            cuts.extend((center-.099/span, center+.099/span))
            faces.extend((GLASS, SEAL))
        if self.near:
            cuts.append(back-.046/span)
            faces.append(GLASS)
        cuts.extend((back, 1.))
        faces.extend((SEAL if self.near else GLASS, self.body))
        if self.near:
            for i in reversed(range(len(faces))):
                if faces[i] == GLASS:
                    cuts.insert(i+1, .5*(cuts[i]+cuts[i+1]))
                    faces.insert(i+1, GLASS)
        return cuts, faces if self.near else [SMOKED if f == GLASS else f for f in faces]

    def top(self):
        # Both adjoining pieces use the exact same edge knots at every level.
        width = [(0., .30, .58, .77, .89, .946, 1.), (0., .55, .88, 1.), (0., .88, 1.)][self.lod]
        self.across = [-u for u in width[:0:-1]]+list(width)
        glass = [(0., .039, .077, .19, .45, .70, .83, .905, .944, 1.),
                 (0., .087, .52, .9, 1.), (0., 1.)][self.lod]
        front = [(0., .15, .38, .63, .85, 1.), (0., .41, 1.), (0., 1.)][self.lod]
        deck = (0., .53, 1.) if self.near else (0., 1.)
        self.belt = []

        def glazing(j, i):
            edge = max(abs(self.across[i]), abs(self.across[i+1]))
            if edge > .97:
                return self.body
            if not self.far and (j in (0, len(glass)-2) or self.near and (edge > .91 or j in (1, len(glass)-3))):
                return SEAL
            return GLASS if self.near else SMOKED

        def roof(j, i):
            edge = max(abs(self.across[i]), abs(self.across[i+1]))
            if self.wagon and edge <= (.77 if self.near else .88) and .15 < steps[j] and steps[j+1] < .81:
                return SMOKED
            return self.body

        for part, steps in enumerate((front, glass, self.window(1.)[0], glass[::-1], deck)):
            if part == 3:
                steps = [1-h for h in steps]
            rows = []
            for t in steps:
                section = self.section(part, t)
                rows.append([self.skin(part, t, u) for u in self.across])
                if part in (0, 4) and t < 1:
                    self.belt.append(section[2:])
            self.grid(rows, glazing if part in (1, 3) else roof if part == 2 else self.body, view='top')
            if self.near:
                self.trim(part, steps)
            elif part == 2 and not self.far and (self.wagon or self.van):  # The roof rails' glint.
                for side in (-1, 1):
                    self.grid([[self.skin(part, t, side*(.87+q), .06) for q in (-.035, .03)] for t in steps[1:-1]], BRIGHT, reverse=side < 0, view='top')
            if part == 0:
                self.belt.extend(self.cabin(t, 0.) for t in self.window(0.)[0][:-1])
        self.belt.append(self.controls[-1][2:])
        self.belt_y = [p[1] for p in self.belt]

        def side_glass(j, i):
            if panels[i] == self.body:
                return self.body
            if self.near and j in (0, len(glass)-2):
                return BRIGHT if j == 0 else self.body
            if self.near and j in (1, len(glass)-3) or not self.far and not self.near and j in (0, len(glass)-2):
                return SEAL
            if self.van and i > 4 and panels[i] == GLASS:
                return PRIVACY
            return panels[i]

        for side in (-1, 1):
            rows = []
            for height in glass:
                cuts, panels = self.window(height)
                rows.append([(x*side, y, z) for x, y, z in (self.cabin(t, height) for t in cuts)])
            self.grid(rows, side_glass, reverse=side < 0)

    def trim(self, part, steps):
        def strip(u0, u1, lift, finish):
            path = [[self.skin(part, t, u, lift) for u in (u0, u1)] for t in steps]
            self.grid(path, finish, view='top')

        if part in (0, 2, 4):
            for side in (-1, 1):
                seam = .77 if part != 2 else .87
                strip(side*seam-.006, side*seam+.006, .024, BLACK)
        if part == 2 and (self.wagon or self.van):
            for side in (-1, 1):
                rails = []
                for t in steps:
                    arch = min(1., min(t, 1-t)*9)
                    rails.append([self.skin(part, t, side*(.87+q), h*arch+.01) for q, h in
                                  ((-.042, 0.), (-.031, .066), (.02, .068), (.04, 0.))])
                self.grid(rails, lambda j, i: BRIGHT if i == 1 and j > 0 and j < len(steps)-2 else BLACK,
                          reverse=side < 0, view='top')
        if part == 1 or part == 3 and (self.hatch or self.wagon or self.van):
            # The wiper blades follow the curvature of the glass.
            runs = [(-.81, -.07), (-.015, .70)] if part == 1 else [(-.016, .71)]
            for lo, hi in runs:
                rows = []
                for i in range(6):
                    u = lo+(hi-lo)*i/5
                    t = .16-.05*i/5
                    if part == 3:
                        t = 1-t
                    rows.append([self.skin(part, t+q, u, .03) for q in (-.008, .008)])
                self.grid(rows, SEAL, view='top', reverse=True)
                base_t = .038 if part == 1 else .955
                mid_t = .137 if part == 1 else .863
                base = hi if part == 1 else lo
                arm = [[self.skin(part, h, u+q, .055) for q in (-.012, .012)]
                       for h, u in ((base_t, base), (mid_t, .5*(lo+hi)))]
                self.grid(arm, BLACK, view='top', reverse=part == 3)
        if part == 3 and (self.wagon or self.hatch or self.van):
            # Integrated hatch lip and high-mounted stop lamp.
            edge = [self.skin(part, 0., u) for u in self.across]
            fin = [(x, y+.225*(1-u*u), z-.028) for (x, y, z), u in zip(edge, self.across)]
            self.grid([edge, fin], self.body, view='top')
            lamp = [(x, y-.008, z-.058) for x, y, z in fin]
            self.grid([fin, lamp], lambda j, i: (ALLOY, (1., .07, .04))
                      if abs(self.across[i]+self.across[i+1]) < .7 else self.body, view='rear')

    def waist(self, y):
        i = min(len(self.belt)-2, max(0, bisect_right(self.belt_y, y)-1))
        a, b = self.belt[i:i+2]
        return interpolate(a, b, (y-a[1])/(b[1]-a[1]))

    def side(self, sign, y, z, offset=0.):
        x, _, top = self.waist(y)
        t = (z-self.sill)/(top-self.sill)
        shoulder = min(.16, self.half-x)
        x += shoulder*(1-t**8) - .12*(1-t)**5 - .076*sin(pi*t)**2
        press = min(abs(y-yc)-r for yc, r in self.axles)
        x += .047*max(0., 1-abs(t-.74)/.075)*min(1., max(0., press*3.))
        return sign*(x+offset), y, z

    def flank(self, side):
        # The rocker climbs round each wheel. The turned-in lip and wheel well use
        # exactly the same samples as the skin, including the station joins.
        columns = list(self.belt_y)
        arches = []
        steps = (14, 6, 4)[self.lod]
        for y, radius in self.axles:
            span = radius+.098
            lip = [(y-span-.016, self.sill)]
            lip += [(y-span*cos(pi*i/steps), radius+span*sin(pi*i/steps)) for i in range(steps+1)]
            lip.append((y+span+.016, self.sill))
            if self.far:
                lip = [lip[0], lip[2], lip[3], lip[-3], lip[-1]]
            arches.append(lip)
            columns.extend(p[0] for p in lip)

        def low(y):
            for arch in arches:
                for a, b in zip(arch, arch[1:]):
                    if a[0] <= y <= b[0]:
                        return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])
            return self.sill

        columns = sorted(set(columns))
        foot = [low(y) for y in columns]
        rows = [[self.side(side, y, z+(self.waist(y)[2]-z)*t) for y, z in zip(columns, foot)] for t in self.bands()]
        # Local ambient occlusion below the belt crease and in the sill recess.
        # Multiplication in linear space preserves the ratio under all 19 paint swaps.
        occlusion = [(.56, .64, .76, 1., .79, .98, 1., 1., .91), (.65, 1., 1., .95), (.68, 1.)][self.lod]
        self.grid([rows[0], rows[-1]] if self.far else rows, self.body, reverse=side < 0, occlusion=occlusion,
                  round_ends=True)

        for lip, (yc, radius) in zip(arches, self.axles):
            i, j = columns.index(lip[0][0]), columns.index(lip[-1][0])
            edge = rows[0][i:j+1]
            inside = [(side*(self.half-.60), y, z) for x, y, z in edge]
            if self.near:
                flare = []
                for dr, lift in ((0., .004), (.036, .044), (.098, .008)):
                    arc = []
                    for x, y, z in edge:
                        dy = dr*(y-yc)/(radius+.098)
                        dz = dr*max(0., z-radius)/(radius+.098)
                        arc.append(self.side(side, y+dy, z+dz, lift))
                    flare.append(arc)
                self.grid(flare, BLACK if self.hatch else self.body, reverse=side < 0)
                fold = [(x-.046*side, y, z-.021) for x, y, z in edge]
                self.grid([fold, edge], BLACK if self.hatch else self.body, reverse=side < 0)
                edge = fold
            self.grid([inside, edge], SEAL, reverse=side < 0)
            back = [(side*(self.half-.60), y, z) for y, z in lip]
            self.flat(STEEL, back if side < 0 else back[::-1], SEAL[1])

        if self.far:
            return
        for a, b in ((columns[0], arches[0][0][0]), (arches[0][-1][0], arches[1][0][0]),
                     (arches[1][-1][0], columns[-1])):
            rail = [p for p in rows[0] if a <= p[1] <= b]
            ledge = [(x-side*.07, y, z-.083) for x, y, z in rail]
            self.grid([ledge, rail], BLACK, reverse=side < 0)
        if self.near:
            self.doors(side)

    def bands(self):
        return [(0., .09, .25, .48, .665, .74, .82, .94, 1.), (0., .44, .85, 1.), (0., .66, 1.)][self.lod]

    def bumper(self, sign, u, t, lift=0.):
        section = self.controls[0 if sign < 0 else -1]
        top = self.skin(0, 0., u) if sign < 0 else self.skin(4, 1., u)
        lift *= min(1., (1-abs(u))*7)
        u *= 1-.27*(1-abs(u)**4) if sign < 0 else 1.
        edge = section[3]
        x = self.side(1, edge, self.sill+(section[-1]-self.sill)*t)[0]
        if sign < 0:
            x += (.26 if self.van else .15)*max(0., 1-abs(u)/.82)*max(0., 1-abs(t-.69)/.27)
        # Turn the corners through the same cross section as the hood and trunk.
        nose = (self.end-.04-abs(section[0]))*4*t*(1-t) - .07*(1-t)**5
        return u*x + u**5*lift, top[1]+sign*(nose*(1-u*u)+lift), self.sill+(top[2]-self.sill)*t

    def fascia(self, sign):
        face = 'front' if sign < 0 else 'rear'
        bands = self.bands()

        def paint(j, i):
            if self.near and sign < 0 and j in (1, 3, 4, 5) and abs(self.across[i]+self.across[i+1]) < 1.16:
                return None  # The two intakes and their returned edges are modelled below.
            return self.body

        rows = [[self.bumper(sign, u, v) for u in self.across] for v in bands]
        ao = [(.62, .85, .88, 1., 1., 1., 1., .94, 1.), (.68, 1., 1., 1.), (.68, 1., 1.)][self.lod]
        self.grid(rows, paint, reverse=sign > 0, view=face, occlusion=ao, round_ends=True)
        if not self.far:
            lower = [(x, y-.048*sign, z-.083) for x, y, z in rows[0]]
            self.grid([lower, rows[0]], BLACK, reverse=sign > 0, view=face)

        def insert(cols, style, lift, side=1, slope=0., surround=False):
            steps = 2 if self.near and max(b-a for _, a, b in cols) > .17 else 1
            panel = [[self.bumper(sign, side*u, a+(b-a)*j/steps, lift-slope*j/steps) for u, a, b in cols]
                     for j in range(steps+1)]
            self.grid(panel, style, reverse=side == sign, view=face)
            if surround:
                # Return the lens to the panel so an oblique view sees its housing.
                rim = panel[0] + [r[-1] for r in panel[1:-1]] + panel[-1][::-1] + [r[0] for r in panel[-2:0:-1]]
                rim.append(rim[0])
                depth = .095 if self.near else .18
                inset = [(x, y-sign*depth, z) for x, y, z in rim]
                # The narrow top and bottom returns meet at a hard corner.
                # A shared normal here would point inside a swept lamp tip.
                for i in range(len(rim)-1):
                    quad = [inset[i], inset[i+1], rim[i+1], rim[i]]
                    self.flat(STEEL, quad[::-1] if side == sign else quad, SEAL[1])

        def strip(width, a, b, style, lift, slope=0.):
            cuts = [-width, *(u for u in self.across if abs(u) < width-.02), width]
            insert([(u, a, b) for u in cuts], style, lift, slope=slope)

        if sign < 0:
            if self.near:
                self.grille(bands[1:3])
                self.grille(bands[3:7])
            else:
                strip(.56, .48, .82, SEAL, .036)
                if not self.far:
                    strip(.56, .09, .25, SEAL, .035)
                    strip(.55, .67, .70, BRIGHT, .06)
        elif self.near:
            strip(.51, .775, .82, BRIGHT, .056, .031)
            strip(.78, .022, .144, BLACK, .03)
            strip(.69, .147, .18, (ALLOY, (.74, .74, .74)), .046, .022)
            strip(.77, .31, .323, SEAL, .036)

        for side in (-1, 1):
            if self.far:
                # Place the lamps directly on the low-poly face.
                a = rows[1][1 if side < 0 else -2]
                b = rows[1][2]
                c = rows[2][1 if side < 0 else -2]
                d = rows[2][2]
                lamp = [[add(interpolate(p, q, t), (0., sign*.03, 0.)) for t in (0., .39)]
                        for p, q in ((a, b), (interpolate(a, c, .52), interpolate(b, d, .49)))]
                self.grid(lamp, BRIGHT if sign < 0 else RUBY, reverse=side != sign, view=face)
                continue
            if sign < 0:
                # The taller van carries a deeper, squarer lens. The compact's
                # pointed outer tip sweeps upwards along the line of the fender.
                corner = (.592, .566, .854) if self.van else (.592, .627, .834)
                tip = (.975, .766, .904) if self.van else (.975, .862, .982 if self.hatch else .94)
                lamp = [corner, (.68, .58, .85), (.77, .63, .89), (.89, .71, .925), tip]
                lens = (ALLOY, (.51, .58, .62))
            else:
                tip = (.979, .556, .841) if self.van else (.987, .634, .887 if self.hatch else .84)
                lamp = [(.405, .565, .72), (.59, .53, .73), (.77, .549, .754), (.89, .556, .79), tip]
                lens = RUBY
            insert(lamp, SEAL, .026, side, surround=True)
            low, high = (.027, .018) if sign < 0 else (.040, .032)  # The tail lamp's dark frame shows all round.
            insert([(u, a+low, b-high) for u, a, b in lamp], lens, .052, side)
            if self.near:
                running, top, deep = (LENS, .026, .048) if sign < 0 else (GLOW, .058, .022)
                insert([(u, b-top-deep, b-top) for u, _, b in lamp], running, .075, side, .017)
                if sign < 0:
                    self.projector(side, .679, .704, .063, .095)
                    self.projector(side, .796, .738, .043, .069)
                    insert([(.874, .733, .853), (.937, .80, .857)], (STEEL, (1., .54, .08)), .072, side, .024)
                else:
                    insert([(.43, .62, .666), (.59, .60, .652), (.7, .61, .673)], BRIGHT, .071, side, .017)
                    insert([(.716, .578, .635), (.844, .594, .656), (.895, .598, .662)], running, .087, side, .03)
                insert([(.668, .108, .294), (.784, .115, .312), (.894, .152, .27)], SEAL, .056, side)
                insert([(.708, .163, .211), (.794, .173, .227), (.855, .184, .22)],
                       BRIGHT if sign < 0 else running, .082, side, .042)

        if not self.far:
            width = .30 if sign < 0 else .244
            t = .302 if sign < 0 else .435
            strip(width+.018, t-.016, t+.15, SEAL, .03)
            strip(width, t, t+.132, (STEEL, (1., .97, .87)), .055)
            if self.near:
                insert([(-width, t, t+.132), (-width+.036, t, t+.132)], (STEEL, (.18, .32, .54)), .08)

    def grille(self, bands):
        """Open bumper apertures, bevelled surrounds and recessed radiator vanes."""
        cuts = [u for u in self.across if abs(u) <= .58]
        lo, hi = bands[0], bands[-1]
        opening = [(u, lo) for u in cuts]+[(cuts[-1], t) for t in bands[1:]]
        opening += [(u, hi) for u in cuts[-2::-1]]+[(cuts[0], t) for t in bands[-2:0:-1]]
        panel = []
        for width, lift in ((1., 0.), (.982, .017), (.94, -.01), (.917, -.078)):
            rim = [self.bumper(-1, u*width, (lo+hi)*.5+(t-(lo+hi)*.5)*width, lift) for u, t in opening]
            panel.append(rim+[rim[0]])
        main = hi > .4
        self.grid(panel[:2], BRIGHT if main else BLACK, closed=True, view='front')
        self.grid(panel[1:], lambda j, i: BRIGHT if main and j == 0 else BLACK, closed=True, view='front')
        self.grid([[self.bumper(-1, u*.917, (lo+hi)*.5+(t-(lo+hi)*.5)*.917, -.078) for u in cuts] for t in bands],
                  SEAL, view='front')
        count = (4 if self.van else 3 if self.wagon else 2) if main else 2
        for n in range(count):
            t = lo+(hi-lo)*(n+1)/(count+1)
            rows = [[self.bumper(-1, u*.935, t+dt, depth) for u in cuts]
                    for dt, depth in ((-.009, -.043), (0., -.012), (.014, -.049))]
            self.grid(rows, lambda j, i: BRIGHT if main and j and not self.hatch else BLACK, view='front')

    def projector(self, side, u, t, width, height):
        angles = [tau*i/10 for i in range(11)]
        rows = [[self.bumper(-1, side*(u+width*cos(a)*r), t+height*sin(a)*r, lift) for a in angles]
                for r, lift in ((1., .052), (.92, .076), (.68, .065), (.57, .086), (.005, .103))]
        self.grid(rows, lambda j, i: (SEAL, LENS, BRIGHT, (STEEL, (.59, .71, .84)))[j],
                  closed=True, reverse=side < 0, view='front')

    def tyre(self, side, y, radius):
        n = (20, 12, 6)[self.lod]
        x = self.half-.084

        def point(setback, r, a):
            return side*(x-setback), y+radius*r*cos(a), radius*(1+r*sin(a))

        def ring(setback, r):
            return [point(setback, r, tau*k/n-pi/2) for k in range(n+1)]

        def face(setback, r, style, step=1):
            circle = ring(setback, r)[:-1:step]
            self.flat(style[0], circle if side > 0 else circle[::-1], style[1])

        width = .49 if self.hatch or self.van else .45
        if self.far:
            self.grid([ring(width, 1.), ring(.014, 1.)], BLACK, reverse=side < 0, closed=True)
            face(.014, 1., SEAL)
            face(-.014, .66, (ALLOY, (.64, .65, .65)))
            return
        shoulder = .945 if self.near else 1.
        tread = [(width, .95), (width-.054, 1.), (.072, 1.), (.02, shoulder)] if self.near else [(width, 1.), (.02, 1.)]
        self.grid([ring(*p) for p in tread], (TREAD, WHITE), reverse=side < 0, closed=True,
                  uv=lambda j, i: (j/(len(tread)-1), i*4/n))
        # The sidewall lettering lies above the tread in the original tyre layout.
        sidewall = [(.02, shoulder), (.002, .844), (.023, .668)] if self.near else [(.02, 1.), (.023, .668)]
        self.grid([ring(*p) for p in sidewall], (TREAD, (.90, .92, .94)), reverse=side < 0, closed=True,
                  uv=lambda j, i: (-1.38+.37*j/(len(sidewall)-1), i*3/n))
        face(.16, .69, SEAL)
        rim = [(.023, .686), (-.012, .653), (.003, .616), (.144, .56)] if self.near else [(.023, .686), (.016, .56)]
        self.grid([ring(*p) for p in rim], lambda j, i: BRIGHT if j < 2 else BLACK, closed=True, reverse=side < 0,
                  uv=lambda j, i: (.5+.5*rim[j][1]*cos(tau*i/n), .5-.5*rim[j][1]*sin(tau*i/n)))

        if self.near:
            face(.125, .50, (ALLOY, (.49, .49, .48)), 2)
            caliper = [point(.093, r, t) for r, t in ((.42, -.33), (.53, -.35), (.55, .21), (.39, .27))]
            self.flat(STEEL, caliper if side > 0 else caliper[::-1], (.61, .37, .27))

        count = 7 if self.van else 6 if self.wagon else 5
        for i in range(count):
            angle = tau*i/count
            if self.near:
                # A hollow cast spoke with a polished edge, swept into the rim.
                rows = []
                for r, tilt, arc in ((.632, .14, .196), (.35, .07, .224), (.154, 0., .36)):
                    twist = tilt*(1.46 if self.hatch else .52 if self.van else 1.)
                    groove = -.018 if self.hatch else .045
                    rows.append([point(d, r, angle+twist+arc*q) for q, d in
                                 ((-1., .084), (-.79, -.014), (0., groove), (.79, -.014), (1., .089))])
                for start, end, style in ((0, 2, BLACK), (1, 4, BRIGHT), (3, 5, BLACK)):
                    self.grid([row[start:end] for row in rows], style, reverse=side < 0)
            else:
                self.grid([[point(-.01, r, angle+tilt+q) for q in (-arc, arc)]
                           for r, tilt, arc in ((.63, .105, .148), (.12, 0., .36))], BRIGHT, reverse=side < 0)
        face(-.02 if self.near else -.034, .216, BRIGHT, 2)
        if self.near:
            face(-.045, .1, BLACK, 2)
            for i in range(5):
                origin = point(-.045, .151, tau*i/5)
                bolt = [add(origin, (0., .023*cos(t), .023*sin(t))) for t in (0., pi/2, pi, 1.5*pi)]
                self.flat(STEEL, bolt if side > 0 else bolt[::-1], BLACK[1])

    def interior(self):
        front, back = self.controls[3][3], self.controls[12][3]
        shell = self.half-.27
        dash = front+.83
        sill = self.sill+.19
        deck = self.waist(front)[2]-.045
        parcel = self.waist(back)[2]-.1
        for sign in (-1, 1):
            x = sign*shell
            self.flat(FELT, [(x, front, sill), (x, back, sill), (x, back, parcel),
                             (x, front, deck)], (.39, .42, .43), both=True)
        for y, h, lip in ((dash, deck, front-.28), (back-.58, parcel, back+.24)):
            self.flat(FELT, [(-shell, y, h), (shell, y, h), (shell, lip, h), (-shell, lip, h)],
                      (.49, .49, .49), both=True)
            self.flat(FELT, [(-shell, y, sill), (shell, y, sill), (shell, y, h), (-shell, y, h)],
                      (.23, .23, .23), both=True)
        self.flat(FELT, [(-shell, front, sill), (shell, front, sill), (shell, back, sill), (-shell, back, sill)],
                  (.2, .2, .2), both=True)

        def cushion(x, y, z, width, depth, height):
            contour = [(-.8, -1), (.8, -1), (1, 0), (.75, 1), (-.75, 1), (-1, 0), (-.8, -1)]
            rings = [[(x+a*width*r, y+b*depth*r+h*height*.22, z+h*height) for a, b in contour]
                     for h, r in ((0., 1.), (1., .71))]
            self.grid(rings, (FELT, (.71, .72, .70)), closed=True)
            self.flat(FELT, rings[-1][:-1], (.52, .56, .57))

        bench = [self.posts[0]-.12, self.posts[0]+1.79]
        if self.van:
            bench.append(3.21)
        for y in bench:
            high = deck+.16 if y == bench[0] else parcel+.07
            for sign in (-1, 1):
                x = sign*.735
                cushion(x, y, 1.13, .52, .154, high-1.13)
                cushion(x, y+.22, high+.017, .276, .15, .37)

        # The steering column and rim sit on the vehicle's left.
        wheel = [(.735+.33*cos(t), dash+.19-.12*sin(t), deck-.053+.28*sin(t))
                 for t in (tau*i/14 for i in range(15))]
        for a, b in zip(wheel, wheel[1:]):
            self.tube(STEEL, a, b, .034, 3, BLACK[1])
        self.tube(STEEL, wheel[0], wheel[7], .06, 5, BLACK[1])

    def doors(self, side):
        front = self.axles[0][0]+self.axles[0][1]+.24
        post = self.posts[0]
        rear = self.axles[1][0]-self.axles[1][1]-.23

        def edge(y, t, lift=.024):
            return self.side(side, y, self.sill+(self.waist(y)[2]-self.sill)*t, lift)

        for y, tip in ((front, front+.035), (post, post), (rear, rear+.42)):
            seam = []
            for t in (*self.bands()[:6], .78, .82, .86, .90, .94, .968, 1.):
                run = y+(tip-y)*t**3
                seam.append([edge(run+delta, t, .026) for delta in (-.011, .011)])
            self.grid(seam, SEAL, reverse=side < 0)

        for y in (post-.32, post+.32 if self.van else rear-.163):
            sockets = [[edge(y+dy, t, .028) for dy in (-.162*w, .162*w)]
                       for t, w in ((.553, .71), (.597, 1.12), (.643, .74))]
            self.grid(sockets, BLACK, reverse=side < 0)
            grip = [[edge(y+dy, t, lift) for dy, lift in ((-.184, .029), (-.14, d), (.14, d), (.184, .029))]
                    for t, d in ((.574, .036), (.592, .082), (.622, .032))]
            self.grid(grip, lambda j, i: BRIGHT if j == 1 else self.body, reverse=side < 0)
        sill = [[edge(y, t, d) for y in (front-.087, post, rear+.075)]
                for t, d in ((.028, .018), (.081, .071), (.118, .055), (.222, .008))]
        self.grid(sill, lambda j, i: BLACK if self.hatch or j == 0 else BRIGHT if self.van and j == 1 else self.body,
                  reverse=side < 0)
        if self.van:
            self.grid([[edge(y, t) for y in (rear+.27, 3.1, 4.)] for t in (.791, .817)], SEAL, reverse=side < 0)

        # Door mirror. The cap sits on a dark stalk and faces the driver.
        y = front+.26
        z = self.waist(y)[2]+.128
        cx = self.half+.087
        self.tube(STEEL, edge(front+.084, .97), (side*cx, y, z-.04), .07, 6, BLACK[1])
        ring = [(cos(k*tau/10), sin(k*tau/10)) for k in range(11)]
        rows = [[(side*(cx+.205*scale*u), y+offset+.058*u, z+.128*scale*v) for u, v in ring]
                for offset, scale in ((-.139, .19), (-.084, .85), (.037, 1.), (.099, .93), (.099, .78))]
        self.grid(rows, lambda j, i: self.body if j < 3 and i < 6 else SEAL, reverse=side > 0, closed=True)
        self.flat(STEEL, rows[0][:-1] if side > 0 else rows[0][-2::-1], BLACK[1])
        self.flat(ALLOY, rows[-1][-2::-1] if side > 0 else rows[-1][:-1], WHITE)
