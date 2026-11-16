# Builds the "depth_link" prototype network inside /project1.
#
# How to run (TouchDesigner 2023+):
#   1. Open a new project. Alt+T opens the Textport.
#   2. Type this, with the path to this file, and press Enter:
#        exec(open(r'C:/path/to/build_depth_link.py').read())
#   3. Open depth-camera.html in Chrome, press Start, tick "Send to TD".
#
# Running it again rebuilds the network from scratch (it deletes /project1/depth_link first).

ROOT_PATH = '/project1'
PORT = 9980

# ---------------------------------------------------------------------------
# Callback scripts that go into Text DATs inside the network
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
	response['data'] = 'depth_link is running. Point the browser page at ws://<this computer>:%d' % webServerDAT.par.port.eval()
	return response

def onWebSocketOpen(webServerDAT, client, uri):
	print('depth_link: browser connected', client)
	return

def onWebSocketClose(webServerDAT, client):
	print('depth_link: browser disconnected', client)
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
	print('depth_link: listening on port', webServerDAT.par.port.eval())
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

FIREFLIES = r'''
# Script TOP: fireflies that drift through the dark and gather on visitors.
# The main settings are sliders on the depth_link box (Fireflies page); the values
# below are only defaults used when those sliders are missing.
import math
import numpy as np

W, H = 960, 540          # output size (free TD licence: keep each image <= 1280x1280)
COUNT = 400              # number of fireflies
DOT = 2                  # default firefly size in px; the "Firefly size" slider on depth_link overrides this
NEAR = 0.55              # depth 0..1 (1 = closest) that counts as "someone is here"
MIN_PRESENCE = 0.01      # share of the image that must be "near" before fireflies react
PULL = 0.0025            # how strongly fireflies fly to a visitor
WANDER = 0.0012          # random flutter
DAMPING = 0.93           # 1 = no friction
BREATH_SECONDS = 5.0     # length of one slow "breath" of light
COLOR = np.array([1.0, 0.82, 0.35], dtype=np.float32)    # warm firefly glow
FOREST = np.array([0.03, 0.10, 0.06], dtype=np.float32)  # tint for the depth silhouette

def onSetupParameters(scriptOp):
	return

def _read_sliders():
	# take the slider values from the Fireflies page of the depth_link box
	global COUNT, DOT, NEAR, PULL, WANDER, BREATH_SECONDS
	p = parent().par
	def get(name, default):
		par = getattr(p, name, None)
		return par.eval() if par is not None else default
	COUNT = max(1, int(get('Count', COUNT)))
	DOT = max(1, int(get('Dot', DOT)))
	NEAR = float(get('Near', NEAR))
	PULL = 0.005 * float(get('Pull', PULL / 0.005))
	WANDER = 0.003 * float(get('Wander', WANDER / 0.003))
	BREATH_SECONDS = max(0.5, float(get('Breath', BREATH_SECONDS)))

def _state():
	s = parent().fetch('ff_state', None, search=False)
	if s is None or len(s['pos']) != COUNT:
		rng = np.random.default_rng()
		s = {
			'pos': rng.random((COUNT, 2)).astype(np.float32),
			'vel': np.zeros((COUNT, 2), np.float32),
			'target': rng.random((COUNT, 2)).astype(np.float32),
			'phase': rng.random(COUNT).astype(np.float32) * 6.2832,
			'rate': (0.6 + rng.random(COUNT) * 0.8).astype(np.float32),
			'rng': rng,
		}
		parent().store('ff_state', s)
	return s

def onCook(scriptOp):
	_read_sliders()
	s = _state()
	rng = s['rng']
	t = absTime.seconds

	# depth comes from the depth_source TOP: red channel, 0..1, 1 = closest.
	# Feed it from depth_in (browser) now, from a Kinect TOP later.
	src = op('depth_source')
	depth = src.numpyArray(delayed=True) if src is not None else None
	img = np.zeros((H, W, 4), np.float32)
	img[..., 3] = 1.0

	near_xy = None
	if depth is not None and depth.size:
		d = depth[..., 0]
		dh, dw = d.shape
		# faint forest-coloured silhouette of the depth image as background
		ys = (np.arange(H) * dh // H)
		xs = (np.arange(W) * dw // W)
		bg = np.clip(d[ys][:, xs], 0.0, 1.0).astype(np.float32)
		img[..., :3] = bg[..., None] * FOREST
		ny, nx = np.nonzero(d >= NEAR)
		if len(nx) >= MIN_PRESENCE * d.size:
			near_xy = np.stack([(nx + 0.5) / dw, (ny + 0.5) / dh], axis=1).astype(np.float32)

	# pick new targets now and then: a point on the visitor, or a random spot when nobody is there
	pick = rng.random(COUNT) < 0.02
	if pick.any():
		k = int(pick.sum())
		if near_xy is not None:
			s['target'][pick] = near_xy[rng.integers(0, len(near_xy), k)]
		else:
			s['target'][pick] = rng.random((k, 2))

	pos, vel = s['pos'], s['vel']
	vel *= DAMPING
	vel += (s['target'] - pos) * PULL
	vel += (rng.random((COUNT, 2)).astype(np.float32) - 0.5) * WANDER
	pos += vel
	np.clip(pos, 0.0, 1.0, out=pos)

	# every firefly pulses on its own, plus one shared slow breath; brighter when someone is near
	breath = 0.5 + 0.5 * math.sin(t * 2 * math.pi / BREATH_SECONDS)
	glow = 0.5 + 0.5 * np.sin(t * s['rate'] * 2.0 + s['phase'])
	bright = (0.25 + 0.55 * glow + 0.2 * breath) * (1.3 if near_xy is not None else 0.8)

	# paint each firefly as one pixel, then grow it into a DOT x DOT square
	# (box sum via cumulative sums, so big sizes stay fast)
	dot = max(1, int(DOT))
	px = np.clip((pos[:, 0] * (W - 1)).astype(int), 0, W - 1)
	py = np.clip((pos[:, 1] * (H - 1)).astype(int), 0, H - 1)
	layer = np.zeros((H, W, 3), np.float32)
	np.add.at(layer, (py, px), bright[:, None] * COLOR)
	if dot > 1:
		for axis in (0, 1):
			c = np.cumsum(layer, axis=axis)
			layer = c.copy()
			if axis == 0:
				layer[dot:] -= c[:-dot]
			else:
				layer[:, dot:] -= c[:, :-dot]
	img[..., :3] += layer

	np.clip(img, 0.0, 1.0, out=img)
	scriptOp.copyNumpyArray(img)
	return
'''

TICKER = r'''
# Execute DAT: redraw the fireflies every frame
def onFrameStart(frame):
	op('fireflies').cook(force=True)
	return
'''

# ---------------------------------------------------------------------------
# Build the network
# ---------------------------------------------------------------------------

root = op(ROOT_PATH)
old = root.op('depth_link')
if old is not None:
	old.destroy()
net = root.create(baseCOMP, 'depth_link')
net.nodeX, net.nodeY = 0, -300
problems = []

def make(optype, name, col, row, text=None, **pars):
	o = net.create(optype, name)
	o.nodeX, o.nodeY = col * 200, -row * 160
	if text is not None:
		o.text = text
	for key, value in pars.items():
		p = getattr(o.par, key, None)
		if p is None:
			problems.append('%s has no parameter "%s"' % (name, key))
		else:
			try:
				p.val = value
			except Exception as e:
				problems.append('%s.%s: %s' % (name, key, e))
	return o

def wire(src, dst):
	src.outputConnectors[0].connect(dst)

# input: WebSocket server + its callbacks
make(textDAT, 'ws_callbacks', 0, 0, WS_CALLBACKS)
make(webserverDAT, 'webserver1', 1, 0, port=PORT, callbacks='ws_callbacks', active=True)

# stats from the browser as CHOP channels (presence, cx, cy, fps)
stats = make(constantCHOP, 'stats', 2, 0,
	name0='presence', name1='cx', name2='cy', name3='fps')

# depth + camera images
make(textDAT, 'depth_script', 0, 1, image_script('depth'))
depth_in = make(scriptTOP, 'depth_in', 1, 1, callbacks='depth_script')
# the one place the fireflies read depth from: swap its input for a Kinect later
depth_source = make(nullTOP, 'depth_source', 2, 1)
wire(depth_in, depth_source)
make(textDAT, 'cam_script', 0, 2, image_script('cam'))
cam_in = make(scriptTOP, 'cam_in', 1, 2, callbacks='cam_script')

# visual: fireflies + glow
make(textDAT, 'ff_script', 0, 3, FIREFLIES)
ff = make(scriptTOP, 'fireflies', 1, 3, callbacks='ff_script')
glow = make(blurTOP, 'glow', 2, 3, size=14)
try:
	glow.par.size.expr = "parent().par.Glow"
except Exception as e:
	problems.append('glow.size: %s' % e)
wire(ff, glow)
mix = make(compositeTOP, 'mix', 3, 3, operand='add')
wire(glow, mix)
wire(ff, mix)
out = make(nullTOP, 'out1', 4, 3)
wire(mix, out)

# an Execute DAT holds its own script
make(executeDAT, 'ticker', 0, 4, TICKER, framestart=True, active=True)

# sliders on the depth_link box: click it and look at the "Fireflies" parameter page
page = net.appendCustomPage('Fireflies')
def slider(kind, name, label, default, lo, hi):
	try:
		p = (page.appendInt if kind == 'int' else page.appendFloat)(name, label=label)[0]
		p.default = default
		p.val = default
		p.normMin, p.normMax = lo, hi
		p.clampMin = True
		p.min = lo
	except Exception as e:
		problems.append('slider %s: %s' % (name, e))
slider('int', 'Count', 'Number of fireflies', 400, 1, 2000)
slider('int', 'Dot', 'Firefly size (px)', 2, 1, 40)
slider('float', 'Glow', 'Glow size', 14, 0, 60)
slider('float', 'Near', 'Near threshold (1 = closest)', 0.55, 0, 1)
slider('float', 'Pull', 'Pull to visitors', 0.5, 0, 1)
slider('float', 'Wander', 'Flutter', 0.4, 0, 1)
slider('float', 'Breath', 'Breath length (s)', 5, 1, 15)

out.viewer = True
depth_in.viewer = True
cam_in.viewer = True

print('depth_link built at', net.path)
if problems:
	print('Some settings could not be applied, set them by hand:')
	for p in problems:
		print('  -', p)
