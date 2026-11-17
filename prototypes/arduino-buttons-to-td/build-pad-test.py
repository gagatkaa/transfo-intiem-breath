PORT = 'COM7'
p = op('/project1')

pads = p.create(constantCHOP, 'pads')
for i in range(4):
    pads.par['name' + str(i)] = 'pad' + str(i + 1)
    pads.par['value' + str(i)] = 0

cb = p.create(textDAT, 'serial_callbacks')
cb.text = '''def onReceive(dat, rowIndex, message, byteData):
    message = message.strip()
    if message.startswith('PAD') and ':' in message:
        name, val = message.split(':')
        i = int(name[3:]) - 1
        op('pads').par['value' + str(i)] = int(val)
    return
'''

s = p.create(serialDAT, 'serial1')
s.par.port = PORT
s.par.baudrate = 115200
s.par.callbacks = cb
try: s.par.format = 'perline'
except: pass
s.par.active = True

lay = p.create(layoutTOP, 'pad_view')
for i in range(4):
    c = p.create(constantTOP, 'pad' + str(i + 1) + '_box')
    c.par.colorr, c.par.colorg, c.par.colorb = 1, 0.8, 0.2
    c.par.alpha.expr = "0.15 + 0.85 * op('pads')['pad%d']" % (i + 1)
    c.nodeX, c.nodeY = 200, -i * 150
    lay.inputConnectors[i].connect(c)
lay.nodeX = 400
lay.viewer = True