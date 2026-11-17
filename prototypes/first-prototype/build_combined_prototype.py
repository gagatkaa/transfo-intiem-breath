# Builds "combined" inside /project1: the first full prototype of the installation.
#   - depth camera fireflies that gather around visitors (from depth-to-td)
#   - one wall spread over several projectors with edge blending (from multi-projector)
#   - 4 floor pads on an Arduino Pro Micro over USB serial (from arduino-buttons-to-td)
#     Pad 1 = rabbit, Pad 2 = deer, Pad 3 = glowing mushrooms, Pad 4 = trees,
#     all 4 together = the forest breathes in (fireflies gather) and out (burst)
#
# How to run (TouchDesigner 2023+, the free Non-Commercial licence is enough):
#   1. Close the Arduino Serial Monitor and any other TD file that uses the Arduino.
#   2. Open a new project. Alt+T opens the Textport.
#   3. Type this, with the path to this file, and press Enter:
#        exec(open(r'E:/BT/transfo-intiem-breath/prototypes/combined-prototype/td/build_combined_prototype.py').read())
#   4. Save the project as combined.toe (File > Save As).
# The full step-by-step guide is in ../README.md.
#
# Running it again rebuilds the network from scratch.
# For 3 projectors: change PROJECTORS below to 3 and run it again.

ROOT_PATH = '/project1'
WS_PORT = 9980                 # WebSocket port the depth camera page sends to
SERIAL_PORT = 'COM7'           # the Arduino's COM port (also changeable later on the "Pads" page)
PROJECTORS = 2                 # how many projectors (slices) to build
SLICE_W, SLICE_H = 1280, 720   # size of each slice; free TD allows at most 1280x1280 per image
MAX_FIREFLIES = 2000           # upper limit of the "Number of fireflies" slider

# ---------------------------------------------------------------------------
# Input 1: WebSocket server that receives depth, camera and stats from the page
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
	response['data'] = 'combined prototype is running. Point the browser page at ws://<this computer>:%d' % webServerDAT.par.port.eval()
	return response

def onWebSocketOpen(webServerDAT, client, uri):
	print('combined: depth page connected', client)
	return

def onWebSocketClose(webServerDAT, client):
	print('combined: depth page disconnected', client)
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
	print('combined: listening for the depth page on port', webServerDAT.par.port.eval())
	return

def onServerStop(webServerDAT):
	return
'''

def image_script(key):
	return r'''
# Script TOP: shows the latest "KEY" image received from the browser.
def onSetupParameters(scriptOp):
	return

def onCook(scriptOp):
	img = parent().fetch('KEY', None, search=False)
	if img is not None:
		scriptOp.copyNumpyArray(img)
	return
'''.replace('KEY', key)

# ---------------------------------------------------------------------------
# Input 2: the Arduino pads (same as prototypes/arduino-buttons-to-td).
# The Arduino sends lines like "PAD1:1" (pressed) and "PAD1:0" (released).
# ---------------------------------------------------------------------------

SERIAL_CALLBACKS = r'''
# Serial DAT callbacks: turns "PAD1:1" / "PAD1:0" lines from the Arduino into the pads CHOP
def onReceive(dat, rowIndex, message, byteData):
	message = message.strip()
	if message.startswith('PAD') and ':' in message:
		name, val = message.split(':', 1)
		try:
			i = int(name[3:]) - 1
			v = int(val)
		except ValueError:
			return
		if 0 <= i < 4:
			op('pads').par['value' + str(i)] = v
	return
'''

# ---------------------------------------------------------------------------
# The "world" script: runs every frame on the CPU. It moves the fireflies and
# runs the four pad effects, then writes everything into a small float texture
# that the projector slices read:
#   row 0: one pixel per firefly   (x 0..1 across the wall, y 0..1, brightness)
#   row 1: effect data             (rabbit, ripple, mushrooms, gather, pads)
# ---------------------------------------------------------------------------

WORLD = r'''
# Script TOP: fireflies + pad effects for the whole wall.
# Wall units: x runs 0..wall width, y runs 0..1 (bottom..top), 1 unit = one slice height.
import math
import numpy as np

SLICE_ASPECT = __ASPECT__
PROJECTORS = __PROJECTORS__

# --- fireflies (defaults; the sliders on the combined box override these) ---
COUNT = 400
NEAR = 0.55              # depth 0..1 (1 = closest) that counts as "someone is here"
MIN_PRESENCE = 0.01      # share of the depth image that must be "near" before fireflies react
PULL = 0.0025            # how strongly fireflies fly to a visitor
WANDER = 0.0012          # random flutter
DAMPING = 0.93           # 1 = no friction
BREATH_SECONDS = 5.0     # length of one slow "breath" of light

# --- where things are on the wall (share of the wall width, 0 = left, 1 = right) ---
PAD_X = [0.2, 0.4, 0.6, 0.8]     # pad 1..4 dots on the floor; pad 3's mushrooms start here
BUSH_X = [0.07, 0.93]            # the rabbit's two hiding bushes
DEER_TREE_X = 0.36               # the big tree the deer hides behind
GROUND = 0.12                    # height of the forest floor (slice heights)

# --- pad 1: rabbit ---
PEEK_OUT = 0.30          # how far it peeks out of the bush
PEEK_TIME = 0.7          # seconds to peek out
LOOK_TIME = 0.9          # seconds it looks around before hopping
HOP_LEN = 0.30           # length of one hop (slice heights)
HOP_HEIGHT = 0.12        # height of one hop
HOP_TIME = 0.42          # seconds per hop

# --- pad 2: deer ---
DEER_WALK = 0.60         # how far it walks out from behind the tree
DEER_WALK_TIME = 3.0     # seconds to walk out (and back)
DEER_STAND = 7.0         # seconds it stands and breathes (longer while the pad is held)
DEER_BREATH = 4.0        # seconds per breath of the deer

# --- pad 3: mushrooms ---
GROW_TIME = 2.5          # seconds to fully grow while the pad is held
FADE_TIME = 6.0          # seconds to fade out after release

# --- pad 4: trees ---
TREES_ON = 1.5           # seconds for the trees to wake up while held
TREES_OFF = 3.0          # seconds to calm down after release

# --- all 4 pads: the forest breathes in, then out ---
INHALE_TIME = 3.5        # seconds of breathing in (fireflies gather) before the burst
REST_TIME = 2.5          # pause after a burst before the next breath, if all 4 are still held
GATHER_Y = 0.5           # height where the fireflies gather (middle of the wall)
GATHER_RADIUS = 0.25
BURST = 0.05             # burst speed of the fireflies
SPARKS = 900             # extra short-lived fireflies born in the burst
SPARK_LIFE = 5.0         # seconds they live

def onSetupParameters(scriptOp):
	return

def _get(name, default):
	par = getattr(parent().par, name, None)
	return par.eval() if par is not None else default

def _read_sliders():
	global COUNT, NEAR, PULL, WANDER, BREATH_SECONDS
	COUNT = max(1, int(_get('Count', COUNT)))
	NEAR = float(_get('Near', NEAR))
	PULL = 0.005 * float(_get('Pull', PULL / 0.005))
	WANDER = 0.003 * float(_get('Wander', WANDER / 0.003))
	BREATH_SECONDS = max(0.5, float(_get('Breath', BREATH_SECONDS)))

def _wall_width():
	# width of the whole wall in slice heights, same formula as the slice shader
	ov = min(max(float(_get('Overlap', 0.15)), 0.0), 0.5)
	return (PROJECTORS - (PROJECTORS - 1) * ov) * SLICE_ASPECT

def _pads():
	# pad states 0/1: Arduino (pads CHOP) OR the test buttons on the Pads page
	vals = [0, 0, 0, 0]
	chop = op('pads')
	for i in range(4):
		v = 0.0
		if chop is not None:
			ch = chop.chan('pad%d' % (i + 1))
			if ch is not None:
				v = ch.eval()
		if _get('Testpad%d' % (i + 1), 0) or _get('Testall', 0):
			v = 1.0
		vals[i] = 1 if v > 0.5 else 0
	return vals

def _flies(wall_w):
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
			# burst sparks: position, velocity, age
			'sp_pos': np.zeros((0, 2), np.float32),
			'sp_vel': np.zeros((0, 2), np.float32),
			'sp_age': np.zeros(0, np.float32),
		}
		parent().store('ff_state', s)
	return s

def _fx():
	f = parent().fetch('fx_state', None, search=False)
	if f is None:
		f = {
			'last': absTime.seconds, 'prev': [0, 0, 0, 0],
			# rabbit: hidden / peek / hop / rest
			'r_mode': 'hidden', 'r_side': 0, 'r_x': None, 'r_lift': 0.0, 'r_dir': 1.0,
			'r_stretch': 0.0, 'r_t': 0.0, 'r_from': 0.0, 'r_to': 0.0, 'r_wait': 0.0,
			# deer: hidden / out / stand / back
			'd_mode': 'hidden', 'd_t': 0.0, 'd_x': None, 'd_alpha': 0.0, 'd_dir': 1.0,
			'd_walk': 0.0, 'd_breath': 0.0,
			'grow': 0.0, 'trees': 0.0,
			# all 4 pads: idle / inhale / rest
			'b_mode': 'idle', 'b_t': 0.0, 'gather': 0.0, 'flash': -1.0,
		}
		parent().store('fx_state', f)
	return f

def _ease(p):
	p = min(max(p, 0.0), 1.0)
	return p * p * (3 - 2 * p)

def _rabbit(f, dt, pressed, wall_w, rng):
	bush = [BUSH_X[0] * wall_w, BUSH_X[1] * wall_w]
	if f['r_x'] is None:
		f['r_x'] = bush[f['r_side']]
	if pressed and f['r_mode'] == 'hidden':
		# come out of the bush it is hiding in, and hop to the other one
		f['r_mode'] = 'peek'
		f['r_t'] = 0.0
		f['r_dir'] = 1.0 if f['r_side'] == 0 else -1.0
		f['r_x'] = bush[f['r_side']]
	mode = f['r_mode']
	end = bush[1 - f['r_side']]
	if mode == 'peek':
		f['r_t'] += dt
		start = bush[f['r_side']]
		f['r_x'] = start + f['r_dir'] * PEEK_OUT * _ease(f['r_t'] / PEEK_TIME)
		f['r_stretch'] = 0.0
		if f['r_t'] >= PEEK_TIME + LOOK_TIME:
			f['r_mode'] = 'rest'
			f['r_wait'] = 0.0
	elif mode == 'rest':
		f['r_wait'] -= dt
		f['r_stretch'] = 0.0
		if f['r_wait'] <= 0:
			left = (end - f['r_x']) * f['r_dir']
			f['r_from'] = f['r_x']
			# last hop lands exactly in the other bush
			step = left if left < HOP_LEN * 1.4 else HOP_LEN * (0.85 + 0.3 * rng.random())
			f['r_to'] = f['r_x'] + f['r_dir'] * step
			f['r_t'] = 0.0
			f['r_mode'] = 'hop'
	elif mode == 'hop':
		f['r_t'] += dt
		p = min(f['r_t'] / HOP_TIME, 1.0)
		f['r_x'] = f['r_from'] + (f['r_to'] - f['r_from']) * p
		f['r_lift'] = 4 * p * (1 - p) * HOP_HEIGHT
		f['r_stretch'] = math.sin(math.pi * p)
		if p >= 1.0:
			f['r_lift'] = 0.0
			f['r_stretch'] = 0.0
			if abs(end - f['r_x']) < 0.01:
				f['r_mode'] = 'hidden'
				f['r_side'] = 1 - f['r_side']
				f['r_x'] = end
			else:
				f['r_mode'] = 'rest'
				# a short pause between hops, sometimes a longer look around
				f['r_wait'] = 0.1 + 0.2 * rng.random() + (0.8 if rng.random() < 0.15 else 0.0)

def _deer(f, dt, pressed, held, wall_w):
	home = DEER_TREE_X * wall_w
	if f['d_x'] is None:
		f['d_x'] = home
	if pressed and f['d_mode'] == 'hidden':
		f['d_mode'] = 'out'
		f['d_t'] = 0.0
	mode = f['d_mode']
	f['d_t'] += dt
	if mode == 'out':
		p = min(f['d_t'] / DEER_WALK_TIME, 1.0)
		f['d_dir'] = 1.0
		f['d_x'] = home + DEER_WALK * _ease(p)
		f['d_alpha'] = _ease(p * 1.6)
		f['d_walk'] += dt * 2.2 * (1.0 - 0.7 * p)
		if p >= 1.0:
			f['d_mode'] = 'stand'
			f['d_t'] = 0.0
	elif mode == 'stand':
		# stands still and breathes; stays as long as someone is on the pad
		if f['d_t'] >= DEER_STAND and not held:
			f['d_mode'] = 'back'
			f['d_t'] = 0.0
	elif mode == 'back':
		p = min(f['d_t'] / DEER_WALK_TIME, 1.0)
		f['d_dir'] = -1.0
		f['d_x'] = home + DEER_WALK * (1.0 - _ease(p))
		f['d_alpha'] = 1.0 - _ease((p - 0.4) / 0.6)
		f['d_walk'] += dt * 2.2 * (0.3 + 0.7 * p)
		if p >= 1.0:
			f['d_mode'] = 'hidden'
			f['d_alpha'] = 0.0
	# the chest rises and falls, slowly
	f['d_breath'] = math.sin(absTime.seconds * 2 * math.pi / DEER_BREATH)

def onCook(scriptOp):
	_read_sliders()
	wall_w = _wall_width()
	s = _flies(wall_w)
	f = _fx()
	rng = s['rng']
	t = absTime.seconds
	dt = min(max(t - f['last'], 0.0), 0.1)
	f['last'] = t
	scale = np.array([wall_w, 1.0], np.float32)

	pads = _pads()
	down = [pads[i] == 1 and f['prev'][i] == 0 for i in range(4)]   # just pressed
	f['prev'] = pads
	all4 = sum(pads) == 4

	# --- pad 1: the rabbit comes out of its bush and hops to the other bush ---
	_rabbit(f, dt, down[0], wall_w, rng)

	# --- pad 2: the deer steps out from behind the big tree, stands and breathes, walks back ---
	_deer(f, dt, down[1], pads[1] == 1, wall_w)

	# --- pad 3: glowing mushrooms grow while held, fade slowly after ---
	if pads[2]:
		f['grow'] = min(1.0, f['grow'] + dt / GROW_TIME)
	else:
		f['grow'] = max(0.0, f['grow'] - dt / FADE_TIME)

	# --- pad 4: the trees sway and their leaves glow in a breathing rhythm while held ---
	if pads[3]:
		f['trees'] = min(1.0, f['trees'] + dt / TREES_ON)
	else:
		f['trees'] = max(0.0, f['trees'] - dt / TREES_OFF)

	# --- all 4 pads: breathe in (fireflies gather, light swells), then breathe out (burst) ---
	gx, gy = 0.5 * wall_w, GATHER_Y
	burst = False
	f['b_t'] += dt
	if f['b_mode'] == 'idle':
		if all4:
			f['b_mode'] = 'inhale'
			f['b_t'] = 0.0
	elif f['b_mode'] == 'inhale':
		f['gather'] = min(1.0, f['b_t'] / INHALE_TIME)
		if f['b_t'] >= INHALE_TIME or not all4:
			# breathe out: a full breath, or someone stepped off halfway
			burst = f['gather'] > 0.25
			f['b_mode'] = 'rest'
			f['b_t'] = 0.0
	elif f['b_mode'] == 'rest':
		if f['b_t'] >= REST_TIME:
			f['b_mode'] = 'idle'
	if f['b_mode'] != 'inhale':
		f['gather'] = max(0.0, f['gather'] - dt / 0.3)
	if f['flash'] >= 0:
		f['flash'] += dt
		if f['flash'] > 3.0:
			f['flash'] = -1.0

	# --- firefly movement (same as depth-to-td, positions in wall units) ---
	src = op('depth_source')
	depth = src.numpyArray(delayed=True) if src is not None else None
	near_xy = None
	if depth is not None and depth.size:
		d = depth[..., 0]
		dh, dw = d.shape
		ny, nx = np.nonzero(d >= NEAR)
		if len(nx) >= MIN_PRESENCE * d.size:
			near_xy = np.stack([(nx + 0.5) / dw * wall_w, (ny + 0.5) / dh], axis=1).astype(np.float32)

	pos, vel, target = s['pos'], s['vel'], s['target']
	pull = PULL
	if f['b_mode'] == 'inhale':
		# everyone flies to the middle of the wall, closer and closer
		ang = rng.random(COUNT) * 6.2832
		rad = np.sqrt(rng.random(COUNT)) * GATHER_RADIUS * (1.3 - 0.7 * f['gather'])
		pick = rng.random(COUNT) < 0.1
		target[pick, 0] = gx + np.cos(ang[pick]) * rad[pick]
		target[pick, 1] = gy + np.sin(ang[pick]) * rad[pick]
		pull = PULL * (1.5 + 2.0 * f['gather'])
	else:
		if burst:
			# fling every firefly away from the middle, then let them drift back
			away = pos - np.array([gx, gy], np.float32)
			dist = np.maximum(np.linalg.norm(away, axis=1, keepdims=True), 1e-4)
			push = BURST * (0.5 + rng.random((COUNT, 1)))
			vel += (away / dist * push).astype(np.float32)
			target[:] = (rng.random((COUNT, 2)) * scale).astype(np.float32)
			# and many new short-lived fireflies are born, flying out over the whole wall
			ang = rng.random(SPARKS) * 6.2832
			speed = 0.012 + 0.05 * rng.random(SPARKS)
			sv = np.stack([np.cos(ang) * speed * 1.6, np.sin(ang) * speed * 0.7], axis=1).astype(np.float32)
			sp = np.tile(np.array([[gx, gy]], np.float32), (SPARKS, 1)) + sv * (8.0 * rng.random((SPARKS, 1))).astype(np.float32)
			s['sp_pos'] = np.concatenate([s['sp_pos'], sp])
			s['sp_vel'] = np.concatenate([s['sp_vel'], sv])
			s['sp_age'] = np.concatenate([s['sp_age'], rng.random(SPARKS).astype(np.float32) * 0.3])
			f['flash'] = 0.0
		pick = rng.random(COUNT) < 0.02
		if pick.any():
			k = int(pick.sum())
			if near_xy is not None:
				target[pick] = near_xy[rng.integers(0, len(near_xy), k)]
			else:
				target[pick] = rng.random((k, 2)) * scale

	vel *= DAMPING
	vel += (target - pos) * pull
	vel += (rng.random((COUNT, 2)).astype(np.float32) - 0.5) * WANDER
	pos += vel
	np.clip(pos, 0.0, scale, out=pos)

	# sparks: slow down, drift, fade out
	if len(s['sp_age']):
		s['sp_vel'] *= 0.975
		s['sp_vel'] += (rng.random(s['sp_vel'].shape).astype(np.float32) - 0.5) * WANDER
		s['sp_vel'][:, 1] += 0.00008   # float up a little, like warm air
		s['sp_pos'] += s['sp_vel']
		s['sp_age'] += dt
		keep = s['sp_age'] < SPARK_LIFE
		s['sp_pos'], s['sp_vel'], s['sp_age'] = s['sp_pos'][keep], s['sp_vel'][keep], s['sp_age'][keep]

	breath = 0.5 + 0.5 * math.sin(t * 2 * math.pi / BREATH_SECONDS)
	glow = 0.5 + 0.5 * np.sin(t * s['rate'] * 2.0 + s['phase'])
	bright = (0.25 + 0.55 * glow + 0.2 * breath) * (1.3 if near_xy is not None else 0.8)
	bright = bright * (1.0 + 0.6 * f['gather'])
	if f['flash'] >= 0:
		bright = bright * (1.0 + 1.5 * math.exp(-f['flash'] * 2.5))

	nsp = len(s['sp_age'])
	sp_bright = np.zeros(0, np.float32)
	if nsp:
		a = s['sp_age']
		tw = 0.6 + 0.4 * np.sin(a * 9.0 + np.arange(nsp) * 1.7)
		sp_bright = (np.exp(-a / (SPARK_LIFE * 0.35)) * tw * 0.9).astype(np.float32)

	# --- write the texture: row 0 = fireflies + sparks, row 1 = effect data ---
	total = COUNT + nsp
	width = max(total, 16)
	out = np.zeros((2, width, 4), np.float32)
	out[0, :COUNT, 0] = pos[:, 0] / wall_w
	out[0, :COUNT, 1] = pos[:, 1]
	out[0, :COUNT, 2] = bright
	if nsp:
		out[0, COUNT:total, 0] = s['sp_pos'][:, 0] / wall_w
		out[0, COUNT:total, 1] = s['sp_pos'][:, 1]
		out[0, COUNT:total, 2] = sp_bright
	out[0, :, 3] = 1.0
	fx = out[1]
	fx[0] = [f['r_x'], f['r_lift'], f['r_dir'], f['r_stretch']]
	fx[1] = [BUSH_X[0] * wall_w, BUSH_X[1] * wall_w, GROUND, float(_get('Rabbitsize', 0.22))]
	fx[2] = [f['d_x'], f['d_alpha'], f['d_dir'], f['d_walk']]
	fx[3] = [f['grow'], PAD_X[2] * wall_w, f['d_breath'], float(_get('Deersize', 0.42))]
	fx[4] = [gx, gy, f['gather'], f['flash']]
	fx[5] = [float(p) for p in pads]
	fx[6] = [f['trees'], 1.0 if _get('Showpads', 1) else 0.0, breath, float(total)]
	fx[7] = [PAD_X[0] * wall_w, PAD_X[1] * wall_w, PAD_X[2] * wall_w, PAD_X[3] * wall_w]
	fx[8] = [DEER_TREE_X * wall_w, 0.0, 0.0, 0.0]
	scriptOp.copyNumpyArray(out)
	return
'''.replace('__ASPECT__', repr(SLICE_W / SLICE_H)).replace('__PROJECTORS__', str(PROJECTORS))

TICKER = r'''
# Execute DAT: update fireflies and pad effects every frame
def onFrameStart(frame):
	op('world').cook(force=True)
	return
'''

# ---------------------------------------------------------------------------
# The slice shader. Every projector runs the same shader and only knows which
# slice it is, so all slices draw parts of one shared wall and line up across
# the seams.   input 0 = world (fireflies + effects), input 1 = depth_source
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

vec4 fx(int k) { return texelFetch(sTD2DInputs[0], ivec2(k, 1), 0); }

// thin anti-aliased line wherever v crosses a whole number
float gridLine(float v, float width) {
	float d = abs(fract(v - 0.5) - 0.5) / max(fwidth(v), 1e-5);
	return 1.0 - clamp(d - width, 0.0, 1.0);
}

// rough signed distance to an ellipse (good enough for placeholder shapes)
float sdEllipse(vec2 p, vec2 r) { return (length(p / r) - 1.0) * min(r.x, r.y); }
vec2 rot(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
float fill(float d, float aa) { return 1.0 - smoothstep(-aa, aa, d); }

// placeholder rabbit, sitting at the origin, about 1 unit tall (ears included), facing +x
float sdRabbit(vec2 q, float stretch) {
	q.x /= (1.0 + 0.25 * stretch);
	q.y /= (1.0 - 0.12 * stretch);
	float d = sdEllipse(q - vec2(0.0, 0.33), vec2(0.42, 0.29));                    // body
	d = min(d, length(q - vec2(0.36, 0.58)) - 0.19);                              // head
	d = min(d, sdEllipse(rot(q - vec2(0.30, 0.90), 0.25 + 0.5 * stretch), vec2(0.06, 0.24)));  // ear
	d = min(d, sdEllipse(rot(q - vec2(0.42, 0.88), 0.55 + 0.5 * stretch), vec2(0.055, 0.22))); // ear
	d = min(d, sdEllipse(q - vec2(-0.12, 0.05), vec2(0.30, 0.07)));               // back foot
	d = min(d, sdEllipse(q - vec2(0.30 + 0.15 * stretch, 0.05), vec2(0.08, 0.06)));  // front paw
	return d;
}

float sdSegment(vec2 p, vec2 a, vec2 b, float r) {
	vec2 pa = p - a, ba = b - a;
	float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
	return length(pa - ba * h) - r;
}

// placeholder deer, standing at the origin, about 1.1 units tall, facing +x
// walk = walk cycle phase (legs swing), breath = -1..1 (chest rises and falls)
float sdDeer(vec2 q, float walk, float breath) {
	float d = sdEllipse(q - vec2(0.0, 0.62 + 0.006 * breath), vec2(0.42, 0.15 + 0.014 * breath));   // body
	d = min(d, sdEllipse(q - vec2(0.24, 0.62), vec2(0.17, 0.16 + 0.02 * breath)));                   // chest
	d = min(d, sdSegment(q, vec2(0.30, 0.68), vec2(0.45, 0.93), 0.055));                            // neck
	d = min(d, sdEllipse(rot(q - vec2(0.50, 0.97), -0.35), vec2(0.10, 0.065)));                      // head
	d = min(d, sdEllipse(rot(q - vec2(0.60, 0.92), -0.45), vec2(0.075, 0.04)));                      // snout
	d = min(d, sdEllipse(rot(q - vec2(0.43, 1.06), 0.6), vec2(0.028, 0.07)));                        // ear
	d = min(d, sdEllipse(rot(q - vec2(0.47, 1.07), 0.3), vec2(0.028, 0.07)));                        // ear
	// four legs, swinging in pairs while walking
	float s = 6.2832 * walk;
	d = min(d, sdSegment(q, vec2(-0.30, 0.58), vec2(-0.30 + 0.07 * sin(s), 0.0), 0.028));
	d = min(d, sdSegment(q, vec2(-0.24, 0.58), vec2(-0.24 - 0.07 * sin(s), 0.0), 0.028));
	d = min(d, sdSegment(q, vec2(0.22, 0.58), vec2(0.22 - 0.07 * sin(s), 0.0), 0.026));
	d = min(d, sdSegment(q, vec2(0.30, 0.58), vec2(0.30 + 0.07 * sin(s), 0.0), 0.026));
	return d;
}

void main() {
	vec2 uv = vUV.st;
	float idx = uSlice.x;
	float n = uSlice.y;
	float ov = clamp(uSlice.z, 0.0, 0.5);
	float t = uSlice.w;
	int mode = int(uLook.z + 0.5);

	// position on the wall: x runs over the whole wall, 1 unit = slice height
	vec2 res = uTDOutputInfo.res.zw;
	float aspect = res.x / res.y;
	float sliceStep = 1.0 - ov;
	float wallW = (n - (n - 1.0) * ov) * aspect;
	vec2 g = vec2((idx * sliceStep + uv.x) * aspect, uv.y);
	float aa = 1.5 / res.y;   // one or two pixels of soft edge

	vec3 col = vec3(0.0);

	if (mode == 0) {
		vec4 rab = fx(0);      // rabbit: x, lift, facing, stretch
		vec4 env = fx(1);      // bush A x, bush B x, ground y, rabbit size
		vec4 deer = fx(2);     // deer: x, visibility, facing, walk phase
		vec4 mush = fx(3);     // mushrooms grow, mushrooms origin x, deer breath (-1..1), deer size
		vec4 gat = fx(4);      // all 4 pads: x, y, gather (breathe in), flash age (breathe out)
		vec4 pads = fx(5);     // pad 1..4 pressed
		vec4 misc = fx(6);     // trees, show pad dots, forest breath (0..1), number of fireflies + sparks
		vec4 padx = fx(7);     // x of pad 1..4
		vec4 more = fx(8);     // x of the deer's tree
		float ground = env.z;
		float trees = misc.x;
		float breath = misc.z;

		// --- background: placeholder dusk forest (Jan's forest replaces this later) ---
		col = mix(vec3(0.01, 0.03, 0.02), vec3(0.04, 0.10, 0.07), uv.y);
		// pad 4: trees sway and their leaves glow in a breathing rhythm
		float leafGlow = trees * (0.35 + 0.65 * breath);
		float halo = 0.0;
		for (int i = 0; i < 14; i++) {
			float fi = float(i);
			float x = hash(fi + 1.0) * wallW;
			float w = 0.03 + 0.06 * hash(fi + 20.0);
			float swayAmt = 0.004 + 0.05 * trees;
			float sway = swayAmt * sin(t * (0.6 + 0.3 * hash(fi + 30.0)) + fi * 1.3);
			float trunk = 1.0 - smoothstep(w, w + 0.01, abs(g.x - x - sway * uv.y * uv.y));
			col = mix(col, vec3(0.005, 0.012, 0.008), trunk * 0.9);
			// canopy: a few leaf clusters around the top of each trunk
			float leafD = 1e5;
			for (int j = 0; j < 5; j++) {
				float fj = float(j) + fi * 5.0;
				vec2 c = vec2(x + sway + (hash(fj + 50.0) - 0.5) * 0.4, 0.80 + 0.22 * hash(fj + 60.0));
				leafD = min(leafD, length(g - c) - (0.07 + 0.07 * hash(fj + 70.0)));
			}
			float leaves = fill(leafD, aa);
			float speck = 0.8 + 0.2 * sin(g.x * 95.0 + fi) * sin(g.y * 80.0 - fi);
			vec3 leafCol = mix(vec3(0.008, 0.022, 0.013), vec3(0.13, 0.36, 0.15) * speck, leafGlow * (0.6 + 0.4 * hash(fi + 80.0)));
			col = mix(col, leafCol, leaves);
			halo += exp(-max(leafD, 0.0) / 0.04) * (1.0 - leaves);
		}
		col += vec3(0.10, 0.30, 0.13) * halo * leafGlow * 0.08;

		// forest floor
		float floorLine = ground + 0.012 * sin(g.x * 9.0) + 0.006 * sin(g.x * 23.0);
		col = mix(col, vec3(0.012, 0.022, 0.014), fill(g.y - floorLine, aa));

		// --- faint silhouette of the visitors from the depth image, stretched over the wall ---
		float dep = texture(sTD2DInputs[1], vec2(g.x / wallW, uv.y)).r;
		col += dep * vec3(0.03, 0.10, 0.06) * uFly.w;

		// --- pad 2: the deer, behind its big tree ---
		if (deer.y > 0.001) {
			float dsize = mush.w;
			vec2 dq = (g - vec2(deer.x, ground - 0.01)) / dsize;
			dq.x *= deer.z;
			float dd = sdDeer(dq, deer.w, mush.z) * dsize;
			float body = fill(dd, aa);
			vec3 coat = mix(vec3(0.16, 0.11, 0.07), vec3(0.38, 0.28, 0.18), clamp(dq.y, 0.0, 1.0));
			col = mix(col, coat, body * deer.y);
			float dtail = fill((length((dq - vec2(-0.43, 0.70)) / vec2(0.04, 0.06)) - 1.0) * 0.04 * dsize, aa);
			col = mix(col, vec3(0.70, 0.66, 0.60), dtail * deer.y);
			float deye = fill(length(dq - vec2(0.53, 0.99)) - 0.018, aa / dsize);
			col = mix(col, vec3(0.02), deye * deer.y);
			col += vec3(0.6, 0.5, 0.35) * exp(-max(dd, 0.0) / 0.006) * 0.06 * (1.0 - body) * deer.y;
		}
		// the deer's big tree (in front of the deer)
		{
			float x = more.x;
			float sway = (0.003 + 0.03 * trees) * sin(t * 0.5 + 2.0);
			float bark = abs(g.x - x - sway * uv.y * uv.y) - (0.13 - 0.03 * uv.y);
			float roots = length((g - vec2(x, ground)) / vec2(2.2, 1.0)) - 0.10;
			col = mix(col, vec3(0.004, 0.009, 0.006), fill(min(bark, roots), aa));
		}

		// --- pad 3: glowing mushrooms grow along the floor, starting at the pad ---
		if (mush.x > 0.0) {
			float light = 0.0;
			float shape = 0.0;
			for (int i = 0; i < 30; i++) {
				float fi = float(i);
				float mx = (fi + 0.2 + 0.6 * hash(fi + 40.0)) / 30.0 * wallW;
				float delay = abs(mx - mush.y) / wallW;
				float gi = clamp(mush.x * 1.6 - delay * 0.9, 0.0, 1.0);
				gi = gi * gi * (3.0 - 2.0 * gi);
				if (gi <= 0.0) continue;
				float h = gi * (0.04 + 0.07 * hash(fi + 41.0));
				float base = ground + 0.004 * sin(mx * 9.0) - 0.01;
				vec2 p = g - vec2(mx, base);
				float stem = max(abs(p.x) - 0.006 * gi, abs(p.y - h * 0.5) - h * 0.5);
				vec2 cp = p - vec2(0.0, h);
				float capR = (0.022 + 0.02 * hash(fi + 42.0)) * gi;
				float cap = max(sdEllipse(cp, vec2(capR, capR * 0.6)), -cp.y);
				float m = min(stem, cap);
				float pulse = 0.75 + 0.25 * sin(t * 1.3 + fi * 1.7);
				shape = max(shape, fill(m, aa) * pulse);
				light += gi * pulse * exp(-dot(cp, cp) / (0.004 + capR * capR * 4.0));
			}
			col = mix(col, vec3(0.25, 0.95, 0.8), shape * 0.85);
			col += vec3(0.1, 0.6, 0.5) * light * 0.35;
		}

		// --- pad 1: the rabbit, drawn behind its hiding bushes ---
		float size = env.w;
		float bushScale = size / 0.22;
		vec2 q = (g - vec2(rab.x, ground + rab.y - 0.01)) / size;
		q.x *= rab.z;
		float rd = sdRabbit(q, rab.w) * size;
		float rabbit = fill(rd, aa);
		// soft moonlit fur: a bit lighter on top, white tail
		vec3 fur = mix(vec3(0.20, 0.18, 0.16), vec3(0.42, 0.39, 0.35), clamp(q.y, 0.0, 1.0));
		col = mix(col, fur, rabbit);
		float tail = fill(length(q - vec2(-0.42, 0.40)) - 0.10, aa / size);
		col = mix(col, vec3(0.75, 0.73, 0.70), tail);
		float eye = fill(length(q - vec2(0.44, 0.62)) - 0.035, aa / size);
		col = mix(col, vec3(0.02), eye);
		col += vec3(0.6, 0.55, 0.4) * exp(-max(rd, 0.0) / 0.006) * 0.08 * (1.0 - rabbit);  // faint rim glow

		// bushes (in front of the rabbit)
		for (int b = 0; b < 2; b++) {
			float bx = b == 0 ? env.x : env.y;
			vec2 p = (g - vec2(bx, ground)) / bushScale;
			float d = length(p - vec2(-0.15, 0.10)) - 0.15;
			d = min(d, length(p - vec2(0.0, 0.17)) - 0.18);
			d = min(d, length(p - vec2(0.15, 0.10)) - 0.15);
			d = min(d, length(p - vec2(-0.07, 0.24)) - 0.11);
			d = min(d, length(p - vec2(0.09, 0.23)) - 0.10);
			d = max(d, -p.y - 0.02);
			float leaves = 0.6 + 0.4 * hash(floor(p.x * 60.0) + floor(p.y * 60.0) * 7.0);
			col = mix(col, vec3(0.010, 0.030, 0.018) * leaves, fill(d * bushScale, aa));
		}

		// --- all 4 pads, breathing in: the whole forest slowly fills with light ---
		col = col * (1.0 + 0.7 * gat.z) + vec3(0.02, 0.07, 0.05) * gat.z;

		// --- fireflies (and the burst sparks) ---
		int count = min(int(misc.w + 0.5), textureSize(sTD2DInputs[0], 0).x);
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

		// --- all 4 pads: warm glow where the fireflies gather, then a wave of light on the exhale ---
		float gd = length(g - gat.xy);
		col += vec3(1.0, 0.75, 0.3) * gat.z * 0.3 * exp(-gd * gd / 0.05);
		if (gat.w >= 0.0) {
			float fr = gat.w * 1.6;
			float e = (gd - fr) / 0.08;
			col += vec3(1.0, 0.85, 0.5) * exp(-e * e) * exp(-gat.w * 1.2) * 0.5;
			col += vec3(0.25, 0.22, 0.12) * exp(-gat.w * 3.0);
		}

		// --- test helper: small dots on the floor that light up while a pad is pressed ---
		if (misc.y > 0.5) {
			for (int k = 0; k < 4; k++) {
				float on = pads[k];
				float d = length(g - vec2(padx[k], 0.04)) - 0.015;
				col = mix(col, mix(vec3(0.15), vec3(1.0, 0.9, 0.5), on), fill(d, aa) * 0.8);
			}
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

	col = clamp(col * uLook.w, 0.0, 1.0);
	fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
'''

# ---------------------------------------------------------------------------
# Build the network
# ---------------------------------------------------------------------------

root = op(ROOT_PATH)
old = root.op('combined')
if old is not None:
	old.destroy()
net = root.create(baseCOMP, 'combined')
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

# controls on the combined box: click it and use the "Pads", "Fireflies" and "Projectors" pages
def control(page, kind, name, label, default, lo=None, hi=None, menu=None):
	try:
		makers = {'int': page.appendInt, 'float': page.appendFloat, 'toggle': page.appendToggle,
			'menu': page.appendMenu, 'str': page.appendStr,
			'momentary': getattr(page, 'appendMomentary', page.appendToggle)}
		p = makers[kind](name, label=label)[0]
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

pad_page = net.appendCustomPage('Pads')
control(pad_page, 'str', 'Comport', 'Arduino COM port', SERIAL_PORT)
control(pad_page, 'momentary', 'Testpad1', 'Test pad 1 (rabbit)', False)
control(pad_page, 'momentary', 'Testpad2', 'Test pad 2 (deer)', False)
control(pad_page, 'momentary', 'Testpad3', 'Test pad 3 (mushrooms, hold)', False)
control(pad_page, 'momentary', 'Testpad4', 'Test pad 4 (trees, hold)', False)
control(pad_page, 'toggle', 'Showpads', 'Show pad dots on the floor', True)
control(pad_page, 'toggle', 'Testall', 'Test all 4 pads together', False)
control(pad_page, 'float', 'Rabbitsize', 'Rabbit size', 0.22, 0.08, 0.6)
control(pad_page, 'float', 'Deersize', 'Deer size', 0.42, 0.15, 0.9)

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
control(pj_page, 'menu', 'Mode', 'Show', 'scene', menu=[('scene', 'Scene (forest)'), ('grid', 'Alignment grid'), ('flat', 'Flat grey (blend check)')])
control(pj_page, 'float', 'Overlap', 'Overlap (share of each image)', 0.15, 0, 0.5)
control(pj_page, 'toggle', 'Blend', 'Edge blend on', True)
control(pj_page, 'float', 'Gamma', 'Blend gamma', 2.2, 1, 3)
control(pj_page, 'float', 'Brightness', 'Brightness', 1.0, 0, 2)

# --- input 1: depth camera page over WebSocket, stats as CHOP channels ---
make(textDAT, 'ws_callbacks', 0, 0, WS_CALLBACKS)
make(webserverDAT, 'webserver1', 1, 0, port=WS_PORT, callbacks='ws_callbacks', active=True)
make(constantCHOP, 'stats', 2, 0, name0='presence', name1='cx', name2='cy', name3='fps')

make(textDAT, 'depth_script', 0, 1, image_script('depth'))
depth_in = make(scriptTOP, 'depth_in', 1, 1, callbacks='depth_script')
# the one place everything reads depth from: swap its input for a Kinect later
depth_source = make(nullTOP, 'depth_source', 2, 1)
wire(depth_in, depth_source)
make(textDAT, 'cam_script', 0, 2, image_script('cam'))
cam_in = make(scriptTOP, 'cam_in', 1, 2, callbacks='cam_script')

# --- input 2: the Arduino pads over USB serial ---
make(textDAT, 'serial_callbacks', 0, 6, SERIAL_CALLBACKS)
make(constantCHOP, 'pads', 2, 6, name0='pad1', name1='pad2', name2='pad3', name3='pad4')
serial = make(serialDAT, 'serial1', 1, 6, baudrate=115200, callbacks='serial_callbacks')
setpar(serial, 'port', expr='parent().par.Comport')
try:
	serial.par.format = 'perline'
except Exception:
	problems.append('serial1.format: set "Row/Callback Format" to "One Per Line" by hand')
setpar(serial, 'active', True)

# --- world: fireflies + pad effects (32-bit float so positions stay exact) ---
make(textDAT, 'world_script', 0, 3, WORLD)
world = make(scriptTOP, 'world', 1, 3, callbacks='world_script', format='rgba32float')
make(executeDAT, 'ticker', 0, 4, TICKER, framestart=True, active=True)

# --- one slice per projector ---
make(textDAT, 'slice_shader', 3, 0, SHADER)
for i in range(PROJECTORS):
	row = i + 3
	n = i + 1
	s = make(glslTOP, 'slice%d' % n, 3, row,
		pixeldat='slice_shader', outputresolution='custom',
		resolutionw=SLICE_W, resolutionh=SLICE_H)
	wire(world, s, 0)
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

print('combined built at', net.path, 'with', PROJECTORS, 'projectors, Arduino on', SERIAL_PORT)
print('Test without the Arduino: click the combined box, Pads page, press the Test pad buttons.')
print('Depth: open depth-camera.html, press Start, tick "Send to TD".')
print('Projectors: click window1, set Monitor, press "Open as Separate Window". Same for window2.')
if problems:
	print('Some settings could not be applied, set them by hand:')
	for p in problems:
		print('  -', p)
