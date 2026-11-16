# Builds "projector_test" inside /project1: one continuous scene split over
# several projectors, with soft edge blending where the images overlap.
#
# How to run (TouchDesigner 2023+, the free Non-Commercial licence is enough):
#   1. Open a new project. Alt+T opens the Textport.
#   2. Type this, with the path to this file, and press Enter:
#        exec(open(r'C:/path/to/build_projector_test.py').read())
#   3. Click the projector_test box and use its "Projectors" parameter page.
#
# Running it again rebuilds the network from scratch.
# For 3 projectors: change PROJECTORS below to 3 and run it again.

ROOT_PATH = '/project1'
PROJECTORS = 2            # how many projectors (slices) to build
SLICE_W, SLICE_H = 1280, 720   # size of each slice; free TD allows at most 1280x1280 per image

# ---------------------------------------------------------------------------
# The shader. Every slice runs the same shader; it only knows which slice it is,
# so all slices draw parts of one shared "world" and line up across the seams.
# ---------------------------------------------------------------------------

SHADER = r'''
// x = slice index (0, 1, 2), y = number of slices, z = overlap (share of slice width), w = time
uniform vec4 uSlice;
// x = blend on/off, y = gamma, z = mode (0 scene, 1 grid, 2 flat grey), w = brightness
uniform vec4 uLook;

out vec4 fragColor;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

// thin anti-aliased line wherever v crosses a whole number
float gridLine(float v, float width) {
	float d = abs(fract(v - 0.5) - 0.5) / max(fwidth(v), 1e-5);
	return 1.0 - clamp(d - width, 0.0, 1.0);
}

void main() {
	vec2 uv = vUV.st;
	float idx = uSlice.x;
	float n = uSlice.y;
	float ov = clamp(uSlice.z, 0.0, 0.5);
	float t = uSlice.w;
	int mode = int(uLook.z + 0.5);

	// position in the shared world: x runs over the whole wall, 1 unit = slice height
	vec2 res = uTDOutputInfo.res.zw;
	float aspect = res.x / res.y;
	float sliceStep = 1.0 - ov;                     // slices start this far apart (in slice widths)
	float wallW = (n - (n - 1.0) * ov) * aspect;    // width of the whole wall in world units
	vec2 g = vec2((idx * sliceStep + uv.x) * aspect, uv.y);

	vec3 col = vec3(0.0);

	if (mode == 0) {
		// --- scene: dusk forest with drifting fireflies ---
		col = mix(vec3(0.01, 0.03, 0.02), vec3(0.04, 0.10, 0.07), uv.y);
		for (int i = 0; i < 14; i++) {
			float fi = float(i);
			float x = hash(fi + 1.0) * wallW;
			float w = 0.03 + 0.06 * hash(fi + 20.0);
			float trunk = 1.0 - smoothstep(w, w + 0.01, abs(g.x - x));
			col = mix(col, vec3(0.005, 0.012, 0.008), trunk * 0.9);
		}
		for (int i = 0; i < 60; i++) {
			float fi = float(i);
			float speed = 0.04 + 0.08 * hash(fi + 3.0);
			float dir = hash(fi + 9.0) < 0.5 ? -1.0 : 1.0;
			vec2 p;
			p.x = mod(hash(fi + 5.0) * wallW + dir * speed * t, wallW);
			p.y = 0.15 + 0.7 * hash(fi + 7.0) + 0.05 * sin(t * (0.5 + hash(fi)) + fi);
			float d = length(g - p);
			float pulse = 0.55 + 0.45 * sin(t * (1.0 + hash(fi + 11.0)) + fi * 2.0);
			col += vec3(1.0, 0.82, 0.35) * (exp(-d * d * 4000.0) + 0.25 * exp(-d * d * 120.0)) * pulse;
		}
	} else if (mode == 1) {
		// --- grid: for lining the projectors up ---
		vec3 tint = idx < 0.5 ? vec3(0.35, 0.08, 0.08) : (idx < 1.5 ? vec3(0.08, 0.30, 0.10) : vec3(0.08, 0.10, 0.40));
		col = tint * 0.5;
		float lines = max(gridLine(g.x * 10.0, 0.5), gridLine(g.y * 10.0, 0.5));
		float major = max(gridLine(g.x * 2.0, 1.5), gridLine(g.y * 2.0, 1.5));
		col = mix(col, vec3(0.6), lines);
		col = mix(col, vec3(1.0), major);
		// a circle centred in every overlap: it must look like ONE clean circle on the wall
		for (int k = 0; k < 3; k++) {
			float fk = float(k);
			if (fk < n - 1.0) {
				vec2 c = vec2((fk * sliceStep + 1.0 - ov * 0.5) * aspect, 0.5);
				float r = abs(length(g - c) - 0.3);
				col = mix(col, vec3(1.0, 0.9, 0.2), 1.0 - smoothstep(0.004, 0.008, r));
			}
		}
		// projector number as dots at the top middle: 1 dot = projector 1, 2 dots = projector 2 ...
		for (int k = 0; k < 3; k++) {
			float fk = float(k);
			if (fk <= idx) {
				vec2 c = vec2(0.5 * aspect + (fk - idx * 0.5) * 0.07, 0.9);
				vec2 lp = vec2(uv.x * aspect, uv.y);
				col = mix(col, vec3(1.0), 1.0 - smoothstep(0.022, 0.026, length(lp - c)));
			}
		}
	} else {
		// --- flat grey: the overlap should look as bright as the rest ---
		col = vec3(0.5);
	}

	// --- edge blend: fade out over the overlap so two projectors add up to one ---
	if (uLook.x > 0.5 && ov > 0.0) {
		float m = 1.0;
		if (idx > 0.5)     m *= smoothstep(0.0, 1.0, clamp(uv.x / ov, 0.0, 1.0));
		if (idx < n - 1.5) m *= smoothstep(0.0, 1.0, clamp((1.0 - uv.x) / ov, 0.0, 1.0));
		// projectors turn pixel values into light with a curve (~2.2); undo it
		// so the LIGHT of the two fades adds up to 100%
		m = pow(m, 1.0 / max(uLook.y, 0.1));
		col *= m;
	}

	col *= uLook.w;
	fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
'''

# ---------------------------------------------------------------------------
# Build the network
# ---------------------------------------------------------------------------

root = op(ROOT_PATH)
old = root.op('projector_test')
if old is not None:
	old.destroy()
net = root.create(baseCOMP, 'projector_test')
net.nodeX, net.nodeY = 0, -600
problems = []

def setpar(o, key, value=None, expr=None):
	p = getattr(o.par, key, None)
	if p is None:
		problems.append('%s has no parameter "%s"' % (o.name, key))
		return
	try:
		if expr is not None:
			p.expr = expr
		else:
			p.val = value
	except Exception as e:
		problems.append('%s.%s: %s' % (o.name, key, e))

def make(optype, name, col, row, text=None, **pars):
	o = net.create(optype, name)
	o.nodeX, o.nodeY = col * 200, -row * 160
	if text is not None:
		o.text = text
	for key, value in pars.items():
		setpar(o, key, value)
	return o

def wire(src, dst):
	src.outputConnectors[0].connect(dst)

# controls on the projector_test box: click it, "Projectors" parameter page
page = net.appendCustomPage('Projectors')
def custom(kind, name, label, default, lo=None, hi=None, menu=None):
	try:
		maker = {'float': page.appendFloat, 'toggle': page.appendToggle, 'menu': page.appendMenu}[kind]
		p = maker(name, label=label)[0]
		if menu:
			p.menuNames = [m[0] for m in menu]
			p.menuLabels = [m[1] for m in menu]
		if lo is not None:
			p.normMin, p.normMax = lo, hi
			p.clampMin = True
			p.min = lo
		p.default = default
		p.val = default
	except Exception as e:
		problems.append('control %s: %s' % (name, e))
custom('menu', 'Mode', 'Show', 'scene', menu=[('scene', 'Scene (fireflies)'), ('grid', 'Alignment grid'), ('flat', 'Flat grey (blend check)')])
custom('float', 'Overlap', 'Overlap (share of each image)', 0.15, 0, 0.5)
custom('toggle', 'Blend', 'Edge blend on', True)
custom('float', 'Gamma', 'Blend gamma', 2.2, 1, 3)
custom('float', 'Brightness', 'Brightness', 1.0, 0, 2)

make(textDAT, 'slice_shader', 0, 0, SHADER)

for i in range(PROJECTORS):
	row = i + 1
	n = i + 1
	# one GLSL TOP per projector, all running the same shader
	s = make(glslTOP, 'slice%d' % n, 1, row,
		pixeldat='slice_shader', outputresolution='custom',
		resolutionw=SLICE_W, resolutionh=SLICE_H)
	setpar(s, 'vec0name', 'uSlice')
	setpar(s, 'vec0valuex', i)
	setpar(s, 'vec0valuey', PROJECTORS)
	setpar(s, 'vec0valuez', expr='parent().par.Overlap')
	setpar(s, 'vec0valuew', expr='absTime.seconds')
	setpar(s, 'vec1name', 'uLook')
	setpar(s, 'vec1valuex', expr='parent().par.Blend')
	setpar(s, 'vec1valuey', expr='parent().par.Gamma')
	setpar(s, 'vec1valuez', expr='parent().par.Mode.menuIndex')
	setpar(s, 'vec1valuew', expr='parent().par.Brightness')
	s.viewer = True

	# keystone for this projector: drag the corners in the Corner Pin viewer
	pin = make(cornerpinTOP, 'keystone%d' % n, 2, row)
	wire(s, pin)
	out = make(nullTOP, 'out%d' % n, 3, row)
	wire(pin, out)
	out.viewer = True

	# the window that goes full screen on projector n (not opened automatically)
	w = make(windowCOMP, 'window%d' % n, 4, row, winop=out.path, borders=False)
	setpar(w, 'monitor', i + 1)

print('projector_test built at', net.path, 'with', PROJECTORS, 'projectors')
print('Next: click window1, set Monitor to projector 1, then press "Open as Separate Window". Same for window2.')
if problems:
	print('Some settings could not be applied, set them by hand:')
	for p in problems:
		print('  -', p)
