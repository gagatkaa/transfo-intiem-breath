# Builds "firefly_wall" inside /project1: the depth-camera fireflies from the
# depth-to-td prototype, spread over several projectors with edge blending
# (the pattern from the multi-projector prototype). One network, one .toe.
#
# How to run (TouchDesigner 2023+, the free Non-Commercial licence is enough):
#   1. Open a new project. Alt+T opens the Textport.
#   2. Type this, with the path to this file, and press Enter:
#        exec(open(r'E:/path/to/build_firefly_wall.py').read())
#   3. Open depth-camera.html in Chrome, press Start, tick "Send to TD".
#   4. Save the project as firefly_wall.toe (File > Save As).
#
# Running it again rebuilds the network from scratch.
# For 3 projectors: change PROJECTORS below to 3 and run it again.

ROOT_PATH = '/project1'
PORT = 9980
PROJECTORS = 2                 # how many projectors (slices) to build
SLICE_W, SLICE_H = 1280, 720   # size of each slice; free TD allows at most 1280x1280 per image
MAX_FIREFLIES = 2000           # upper limit of the "Number of fireflies" slider

# ---------------------------------------------------------------------------
# Input: WebSocket server that receives depth, camera and stats from the page
# (same as prototypes/depth-to-td)
# ---------------------------------------------------------------------------

WS_CALLBACKS = r'''
# Web Server DAT callbacks: receives depth, camera and stats from depth-camera.html
import json
import struct
import numpy as np

HEADER = 12  # 'DPTH' | kind u8 | channels u8 | 2 pad | width u16 | height u16

def onHTTPRequest(webServerDAT, request, response):
	response['statusCode'] = 200
	response['statusReason'] = 'OK'
	response['data'] = 'firefly_wall is running. Point the browser page at ws://<this computer>:%d' % webServerDAT.par.port.eval()
	return response

def onWebSocketOpen(webServerDAT, client, uri):
	print('firefly_wall: browser connected', client)
	return

def onWebSocketClose(webServerDAT, client):
	print('firefly_wall: browser disconnected', client)
	return

def onWebSocketReceiveText(webServerDAT, client, data):
	try:
		m = json.loads(data)
	except ValueError:
		return
	s = op('stats')
	s.par.value0 = m.get('presence', 0)
	# flip y so it matches TouchDesigner (0 = bottom)
	cx, cy = m.get('cx', -1), m.get('cy', -1)
	s.par.value1 = cx
	s.par.value2 = (1 - cy) if cy >= 0 else -1
	s.par.value3 = m.get('fps', 0)
	return

def onWebSocketReceiveBinary(webServerDAT, client, data):
	if len(data) < HEADER or bytes(data[:4]) != b'DPTH':
		return
	kind, channels, w, h = struct.unpack_from('<BBxxHH', data, 4)
	if len(data) < HEADER + w * h * channels:
		return
	img = np.frombuffer(data, dtype=np.uint8, count=w * h * channels, offset=HEADER)
	# browser rows start at the top, TouchDesigner textures start at the bottom
	img = np.flipud(img.reshape(h, w, channels)).copy()
	if kind == 0:
		parent().store('depth', img)
		op('depth_in').cook(force=True)
	elif kind == 1:
		parent().store('cam', img)
		op('cam_in').cook(force=True)
	return

def onWebSocketReceivePing(webServerDAT, client, data):
	webServerDAT.webSocketSendPong(client, data=data)
	return

def onWebSocketReceivePong(webServerDAT, client, data):
	return

def onServerStart(webServerDAT):
	print('firefly_wall: listening on port', webServerDAT.par.port.eval())
	return

def onServerStop(webServerDAT):
	return
'''

def image_script(key):
	return r'''
# Script TOP: shows the latest "%s" image received from the browser.
def onSetupParameters(scriptOp):
	return

def onCook(scriptOp):
	img = parent().fetch('%s', None, search=False)
	if img is not None:
		scriptOp.copyNumpyArray(img)
	return
''' % (key, key)

# ---------------------------------------------------------------------------
# Fireflies: the movement runs on the CPU (same behaviour as depth-to-td), but
# instead of drawing an image it outputs a tiny texture with one pixel per
# firefly (x across the whole wall, y, brightness). Every projector slice reads
# that texture and draws only its own part of the wall on the GPU. That way the
# fireflies can fly across the seams and no image is ever wider than 1280 px.
# ---------------------------------------------------------------------------

SWARM = r'''
# Script TOP: firefly positions for the whole wall, one pixel per firefly.
# r = x (0..1 across the whole wall), g = y (0..1), b = brightness, a = 1
import math
import numpy as np

SLICE_ASPECT = %(aspect)r
COUNT = 400              # defaults; the sliders on the firefly_wall box override these
NEAR = 0.55              # depth 0..1 (1 = closest) that counts as "someone is here"
MIN_PRESENCE = 0.01      # share of the depth image that must be "near" before fireflies react
PULL = 0.0025            # how strongly fireflies fly to a visitor
WANDER = 0.0012          # random flutter
DAMPING = 0.93           # 1 = no friction
BREATH_SECONDS = 5.0     # length of one slow "breath" of light

def onSetupParameters(scriptOp):
	return

def _read_sliders():
	global COUNT, NEAR, PULL, WANDER, BREATH_SECONDS
	p = parent().par
	def get(name, default):
		par = getattr(p, name, None)
		return par.eval() if par is not None else default
	COUNT = max(1, int(get('Count', COUNT)))
	NEAR = float(get('Near', NEAR))
	PULL = 0.005 * float(get('Pull', PULL / 0.005))
	WANDER = 0.003 * float(get('Wander', WANDER / 0.003))
	BREATH_SECONDS = max(0.5, float(get('Breath', BREATH_SECONDS)))

def _wall_width():
	# width of the whole wall in "slice heights", same formula as the slice shader
	p = parent().par
	n = %(projectors)d
	ov = min(max(float(p.Overlap.eval()) if hasattr(p, 'Overlap') else 0.15, 0.0), 0.5)
	return (n - (n - 1) * ov) * SLICE_ASPECT

def _state(wall_w):
	s = parent().fetch('ff_state', None, search=False)
	if s is None or len(s['pos']) != COUNT:
		rng = np.random.default_rng()
		scale = np.array([wall_w, 1.0], np.float32)
		s = {
			'pos': (rng.random((COUNT, 2)) * scale).astype(np.float32),
			'vel': np.zeros((COUNT, 2), np.float32),
			'target': (rng.random((COUNT, 2)) * scale).astype(np.float32),
			'phase': rng.random(COUNT).astype(np.float32) * 6.2832,
			'rate': (0.6 + rng.random(COUNT) * 0.8).astype(np.float32),
			'rng': rng,
		}
		parent().store('ff_state', s)
	return s

def onCook(scriptOp):
	_read_sliders()
	wall_w = _wall_width()
	s = _state(wall_w)
	rng = s['rng']
	t = absTime.seconds
	scale = np.array([wall_w, 1.0], np.float32)

	# depth comes from the depth_source TOP: red channel, 0..1, 1 = closest.
	# The camera image is stretched over the whole wall (left of the image = left of the wall).
	src = op('depth_source')
	depth = src.numpyArray(delayed=True) if src is not None else None
	near_xy = None
	if depth is not None and depth.size:
		d = depth[..., 0]
		dh, dw = d.shape
		ny, nx = np.nonzero(d >= NEAR)
		if len(nx) >= MIN_PRESENCE * d.size:
			near_xy = np.stack([(nx + 0.5) / dw * wall_w, (ny + 0.5) / dh], axis=1).astype(np.float32)

	# pick new targets now and then: a point on a visitor, or a random spot when nobody is there
	pick = rng.random(COUNT) < 0.02
	if pick.any():
		k = int(pick.sum())
		if near_xy is not None:
			s['target'][pick] = near_xy[rng.integers(0, len(near_xy), k)]
		else:
			s['target'][pick] = rng.random((k, 2)) * scale

	pos, vel = s['pos'], s['vel']
	vel *= DAMPING
	vel += (s['target'] - pos) * PULL
	vel += (rng.random((COUNT, 2)).astype(np.float32) - 0.5) * WANDER
	pos += vel
	np.clip(pos, 0.0, scale, out=pos)

	# every firefly pulses on its own, plus one shared slow breath; brighter when someone is near
	breath = 0.5 + 0.5 * math.sin(t * 2 * math.pi / BREATH_SECONDS)
	glow = 0.5 + 0.5 * np.sin(t * s['rate'] * 2.0 + s['phase'])
	bright = (0.25 + 0.55 * glow + 0.2 * breath) * (1.3 if near_xy is not None else 0.8)

	out = np.ones((1, COUNT, 4), np.float32)
	out[0, :, 0] = pos[:, 0] / wall_w
	out[0, :, 1] = pos[:, 1]
	out[0, :, 2] = bright
	scriptOp.copyNumpyArray(out)
	return
''' % {'aspect': SLICE_W / SLICE_H, 'projectors': PROJECTORS}

TICKER = r'''
# Execute DAT: move the fireflies every frame
def onFrameStart(frame):
	op('swarm').cook(force=True)
	return
'''

# ---------------------------------------------------------------------------
# The slice shader (from the multi-projector prototype). Every projector runs
# the same shader and only knows which slice it is, so all slices draw parts of
# one shared wall and line up across the seams.
#   input 0 = swarm (firefly positions), input 1 = depth_source
# ---------------------------------------------------------------------------

SHADER = r'''
// x = slice index (0, 1, 2), y = number of slices, z = overlap (share of slice width), w = time
uniform vec4 uSlice;
// x = blend on/off, y = gamma, z = mode (0 scene, 1 grid, 2 flat grey), w = brightness
uniform vec4 uLook;
// x = number of fireflies, y = firefly radius, z = glow radius (both in slice heights), w = silhouette strength
uniform vec4 uFly;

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
	int mode = int(uLook.z + 0.5);

	// position on the wall: x runs over the whole wall, 1 unit = slice height
	vec2 res = uTDOutputInfo.res.zw;
	float aspect = res.x / res.y;
	float sliceStep = 1.0 - ov;
	float wallW = (n - (n - 1.0) * ov) * aspect;
	vec2 g = vec2((idx * sliceStep + uv.x) * aspect, uv.y);

	vec3 col = vec3(0.0);

	if (mode == 0) {
		// --- background: placeholder dusk forest (Jan's forest replaces this later) ---
		col = mix(vec3(0.01, 0.03, 0.02), vec3(0.04, 0.10, 0.07), uv.y);
		for (int i = 0; i < 14; i++) {
			float fi = float(i);
			float x = hash(fi + 1.0) * wallW;
			float w = 0.03 + 0.06 * hash(fi + 20.0);
			float trunk = 1.0 - smoothstep(w, w + 0.01, abs(g.x - x));
			col = mix(col, vec3(0.005, 0.012, 0.008), trunk * 0.9);
		}

		// --- faint silhouette of the visitors from the depth image, stretched over the wall ---
		float d = texture(sTD2DInputs[1], vec2(g.x / wallW, uv.y)).r;
		col += d * vec3(0.03, 0.10, 0.06) * uFly.w;

		// --- fireflies ---
		int count = min(int(uFly.x + 0.5), textureSize(sTD2DInputs[0], 0).x);
		float r2 = max(uFly.y * uFly.y, 1e-7);
		float h2 = max(uFly.z * uFly.z, 1e-7);
		float cut = 9.0 * max(r2, h2);   // skip fireflies that are too far away to matter
		float light = 0.0;
		for (int i = 0; i < count; i++) {
			vec4 f = texelFetch(sTD2DInputs[0], ivec2(i, 0), 0);
			vec2 dv = g - vec2(f.r * wallW, f.g);
			float dd = dot(dv, dv);
			if (dd < cut) {
				light += f.b * (exp(-dd / r2) + 0.3 * exp(-dd / h2));
			}
		}
		col += vec3(1.0, 0.82, 0.35) * light;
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

	col = clamp(col * uLook.w, 0.0, 1.0);
	fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
'''

# ---------------------------------------------------------------------------
# Build the network
# ---------------------------------------------------------------------------

root = op(ROOT_PATH)
old = root.op('firefly_wall')
if old is not None:
	old.destroy()
net = root.create(baseCOMP, 'firefly_wall')
net.nodeX, net.nodeY = 0, -300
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

def wire(src, dst, index=0):
	src.outputConnectors[0].connect(dst.inputConnectors[index])

# controls on the firefly_wall box: click it and use the "Fireflies" and "Projectors" pages
def control(page, kind, name, label, default, lo=None, hi=None, menu=None):
	try:
		maker = {'int': page.appendInt, 'float': page.appendFloat,
			'toggle': page.appendToggle, 'menu': page.appendMenu}[kind]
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

ff_page = net.appendCustomPage('Fireflies')
control(ff_page, 'int', 'Count', 'Number of fireflies', 400, 1, MAX_FIREFLIES)
control(ff_page, 'float', 'Dot', 'Firefly size (px)', 3, 1, 40)
control(ff_page, 'float', 'Glow', 'Glow size (px)', 14, 1, 80)
control(ff_page, 'float', 'Near', 'Near threshold (1 = closest)', 0.55, 0, 1)
control(ff_page, 'float', 'Pull', 'Pull to visitors', 0.5, 0, 1)
control(ff_page, 'float', 'Wander', 'Flutter', 0.4, 0, 1)
control(ff_page, 'float', 'Breath', 'Breath length (s)', 5, 1, 15)
control(ff_page, 'float', 'Silhouette', 'Visitor silhouette', 1, 0, 3)

pj_page = net.appendCustomPage('Projectors')
control(pj_page, 'menu', 'Mode', 'Show', 'scene', menu=[('scene', 'Scene (fireflies)'), ('grid', 'Alignment grid'), ('flat', 'Flat grey (blend check)')])
control(pj_page, 'float', 'Overlap', 'Overlap (share of each image)', 0.15, 0, 0.5)
control(pj_page, 'toggle', 'Blend', 'Edge blend on', True)
control(pj_page, 'float', 'Gamma', 'Blend gamma', 2.2, 1, 3)
control(pj_page, 'float', 'Brightness', 'Brightness', 1.0, 0, 2)

# --- input: WebSocket server + its callbacks, stats as CHOP channels ---
make(textDAT, 'ws_callbacks', 0, 0, WS_CALLBACKS)
make(webserverDAT, 'webserver1', 1, 0, port=PORT, callbacks='ws_callbacks', active=True)
make(constantCHOP, 'stats', 2, 0, name0='presence', name1='cx', name2='cy', name3='fps')

# --- depth + camera images ---
make(textDAT, 'depth_script', 0, 1, image_script('depth'))
depth_in = make(scriptTOP, 'depth_in', 1, 1, callbacks='depth_script')
# the one place the fireflies read depth from: swap its input for a Kinect later
depth_source = make(nullTOP, 'depth_source', 2, 1)
wire(depth_in, depth_source)
make(textDAT, 'cam_script', 0, 2, image_script('cam'))
cam_in = make(scriptTOP, 'cam_in', 1, 2, callbacks='cam_script')

# --- fireflies: positions for the whole wall (32-bit float so positions stay exact) ---
make(textDAT, 'swarm_script', 0, 3, SWARM)
swarm = make(scriptTOP, 'swarm', 1, 3, callbacks='swarm_script', format='rgba32float')
make(executeDAT, 'ticker', 0, 4, TICKER, framestart=True, active=True)

# --- one slice per projector ---
make(textDAT, 'slice_shader', 3, 0, SHADER)
for i in range(PROJECTORS):
	row = i + 3
	n = i + 1
	s = make(glslTOP, 'slice%d' % n, 3, row,
		pixeldat='slice_shader', outputresolution='custom',
		resolutionw=SLICE_W, resolutionh=SLICE_H)
	wire(swarm, s, 0)
	wire(depth_source, s, 1)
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
	setpar(s, 'vec2name', 'uFly')
	setpar(s, 'vec2valuex', expr='parent().par.Count')
	setpar(s, 'vec2valuey', expr='parent().par.Dot / %d' % SLICE_H)
	setpar(s, 'vec2valuez', expr='parent().par.Glow / %d' % SLICE_H)
	setpar(s, 'vec2valuew', expr='parent().par.Silhouette')

	# keystone for this projector: drag the corners in the Corner Pin viewer
	pin = make(cornerpinTOP, 'keystone%d' % n, 4, row)
	wire(s, pin)
	out = make(nullTOP, 'out%d' % n, 5, row)
	wire(pin, out)
	out.viewer = True

	# the window that goes full screen on projector n (not opened automatically)
	w = make(windowCOMP, 'window%d' % n, 6, row, winop=out.path, borders=False)
	setpar(w, 'monitor', i + 1)

depth_in.viewer = True
cam_in.viewer = True

print('firefly_wall built at', net.path, 'with', PROJECTORS, 'projectors')
print('Next: open depth-camera.html, press Start, tick "Send to TD".')
print('Then click window1, set Monitor to projector 1, press "Open as Separate Window". Same for window2.')
if problems:
	print('Some settings could not be applied, set them by hand:')
	for p in problems:
		print('  -', p)
