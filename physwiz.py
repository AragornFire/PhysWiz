"""Module docstring :)"""
#
# physwiz.py
#
# A program of functions that evaluate for physics stuff
# By Michael Martinez
#
# Start: 1/15/25
#

def product(lst: list) -> int:
	end = 1
	for i in lst:
		end *= i
	return end

class Unit:
	"""Stores units and conversions"""
	def __init__(self, name, cons: [tuple] = None):
		self.name = name
		self.convs = {}
		if cons:
			for j in cons:
				self.makeconv(j[0], j[1])

	def __repr__(self):
		return self.name

	def makeconv(self, targ, ratio): # Assume host is top of the equation
		self.convs[targ.name] = f"{ratio}/1.0"
		targ.reciconv(self, ratio)

	def reciconv(self, host, ratio):
		self.convs[host.name] = f"1.0/{ratio}"

class UnitGraph:
	"""Holds the units"""
	def __init__(self, *args):
		self.nodes = args

	def traverse(self, start: Unit, end: str):
		queue = []
		queue.append(start)
		visited = {unit.name: False for unit in self.nodes}
		previous = {unit.name: None for unit in self.nodes}
		visited[start] = True

		while queue:
			current = queue.pop(0)

			if current == end:
				break

			for neighbor in findunit(current).convs.keys():
				if not visited[neighbor]:
					visited[neighbor] = True
					previous[neighbor] = current
					queue.append(neighbor)
		else:
			raise ValueError(f"Can't find {end}")

		path = []
		current = findunit(end)
		while current:
			path.append(current)
			current = findunit(previous[current.name])
			if current == start:
				path.append(current)
				break

		return path if path else None

# All units must be defined, their relationships set, and added to the UnitGraph

day = Unit('d')
hor = Unit('hr', [(day, 12.0)])
min = Unit('min', [(hor, 60.0)])
sec = Unit('s', [(min, 60.0)])
mil = Unit('mi')
yrd = Unit('yd', [(mil, 1760.0)])
fee = Unit('ft', [(yrd, 3.0)])
inc = Unit('in', [(fee, 12.0)])
kmt = Unit('km', [(mil, 1.609)])
met = Unit('m', [(kmt, 1000.0)])
mmt = Unit('mm', [(met, 1000.0)])
kgr = Unit('kg')
gra = Unit('g', [(kgr, 1000.0)])
mgr = Unit('mg', [(gra, 1000.0)])
lbs = Unit('lbs', [(kgr, 2.20462)])
onz = Unit('oz', [(lbs, 16.0)])

unitgraph = UnitGraph(sec, min, hor, mmt, met, kmt, mil, day, yrd, fee, inc, mgr, gra, kgr, lbs, onz)

def findunit(otop):
	for unit in unitgraph.nodes:
		name = otop if isinstance(otop, str) else otop.name
		if unit.name == name:
			start = unit
			break
	else:
		raise ValueError(f"Unrecognized unit {otop}")
	return start

def dimensionalAnalyzer(value: str, newunits: str) -> str:
	"""value is like 1200 kg/s and newunits is like g/hr"""
	val, temp = value.split()
	otop, obot = temp.split('/')
	ntop, nbot = newunits.split('/')

	otop = otop.split('|')
	obot = obot.split('|')
	ntop = ntop.split('|')
	nbot = nbot.split('|')

	# Find ntop using otop
	megt = []
	for u in range(len(otop)):
		start = findunit(otop[u])
		megt.append(unitgraph.traverse(start, ntop[u]))
		
	topconvs = []
	for path in megt:
		for un in range(len(path)-1):
			topconvs.append((path[un].convs[path[un+1].name],f"{path[un].name}/{path[un+1].name}"))

	megb = []
	for u in range(len(obot)):
		start = findunit(obot[u])
		megb.append(unitgraph.traverse(start, nbot[u])[::-1])

	botconvs = []
	for path in megb:
		for un in range(len(path)-1):
			botconvs.append((path[un].convs[path[un+1].name],f"{path[un].name}/{path[un+1].name}"))

	alls = [(f"{val}/1.0",f"{temp}")] + topconvs + botconvs
	toplist = []
	botlist = []
	topend = []
	botend = []
	for con in alls: # Grabbing all the tops and bottoms
		consp = con[0].split('/')
		conun = con[1].split('/')
		toplist.append(f"{consp[0]} {conun[0]}")
		botlist.append(f"{consp[1]} {conun[1]}")
		topend.append(float(consp[0]))
		botend.append(float(consp[1]))

	def prettyprint(topl, botl):
		top, mid, bot = [], [], []
		for ind in range(len(topl)):
			tl, bl = len(topl[ind]), len(botl[ind])
			size = max(tl,bl)
			ml = '-'*size
			top.append(f"{topl[ind].center(size)}")
			mid.append(f"{ml}")
			bot.append(f"{botl[ind].center(size)}")
		print('   '.join(top), ' * '.join(mid), '   '.join(bot), sep="\n")

	prettyprint(toplist, botlist)

	tend, bend = product(topend), product(botend)
	if tend > bend:
		tend /= bend
		bend = 1.0
	else:
		bend /= tend
		tend = 1.0

	return f"{tend}/{bend} {newunits}"

def kinematicsSolver(want: str, **kwargs) -> float:
	"""Master function, formats things"""
	return kinehelp(want, kwargs)

def kinehelp(want: str, varsd: dict) -> float:
	"""Function that takes variables and finds the wanted variable's value"""

	if False in [type(i) in [int, float] for i in varsd.values()]:
		raise ValueError("One or more values isn't type int or float") # They all need to be ints or floats! You do the type conversions, not me!

	# Fill out the varsd dict
	keyslsy = varsd.keys()
	for i in ['v', 'v0', 'a', 't', 'x', 'x0', 'm', 'K']:
		if not i in keyslsy:
			varsd[i] = 0.0

	equ = '' # Default value

	match want: # Determine how to calculate what is wanted
		case 'v':
			if varsd['t']:
				if varsd['a']:
					equ = 'v0 + a * t' # Will be evaluated. t and a are minimum required variables for this equation
				elif varsd['x']:
					equ = '(x - x0) / t'
			elif varsd['x'] and varsd['a']:
				equ = '(v0 * v0 + 2 * a * (x - x0))**(1/2)'
			elif varsd['m'] and varsd['K']:
				equ = '(2 * K / m)**(1/2)'
		case 'v0':
			if varsd['v'] and varsd['t']:
				equ = 'v - a * t'
			elif varsd['x']:
				if varsd['t']:
					equ = '(x - x0) / t - (a * t) / 2'
				if varsd['a']:
					equ = '(v * v - 2 * a * (x - x0))**(1/2)'
		case 'a':
			if (varsd['v'] or varsd['v0']) and varsd['t']:
				equ = '(v - v0) / t'
			elif varsd['x']:
				if varsd['t']:
					equ = '(2 * (x - x0) - 2 * v * t) / (t * t)'
				elif varsd['v']:
					equ = '(v * v - v0 * v0) / (2 * x - 2 * x0)'
		case 't':
			if varsd['a']:
				if varsd['v'] or varsd['v0']:
					equ = '(v - v0) / a'
				elif (varsd['x'] - varsd['x0'] != 0.0) and not varsd['v0']:
					equ = '((2 / a) * (x - x0)) ** 0.5'
		case 'x':
			if varsd['t'] and varsd['a']:
				equ = 'x0 + v0 * t + (a * t * t) / 2'
			elif (varsd['v'] or varsd['v0']):
				if varsd['t']:
					equ = '(v - v0) * t * 0.5'
				elif varsd['a']:
					equ = '(v * v - v0 * v0) / (2 * a) + x0'
		case 'x0':
			if varsd['a']:
				if varsd['t']:
					equ = 'x - v * t - (a * t * t) / 2'
				elif varsd['x']:
					equ = 'x - (v * v - v0 * v0) / (2 * a)'
		case 'K':
			if varsd['m']:
				if not varsd['v']:
					varsd['v'] = kinehelp('v', varsd)
				equ = 'm * v * v / 2'
		case 'm':
			if varsd['K'] and varsd['v']:
				equ = '2 * K / (v * v)'
		case _:
			raise ValueError("Need to provide a 'want = '")

	for name, val in varsd.items(): # For eval()
		exec(f"{name} = {val}")

	if not equ:
		raise Exception("Not enough variables to calculate the answer") # Failed to find an equation

	print(f"Solving using: {want} = {equ}") # Printing and evaluating
	return eval(equ)

def significantFinder(value: str, sigfigs: int = 3):
	"""Finds the significant figures"""
	if not '.' in value:
		value += '.0'
	pred, posd = value.split('.')
	sigs = ''
	if len(pred) == 1: #This will handle <0
		if not pred[0] == '0':
			sigs += pred[0]
	else:
		sigs += pred
	staht = False
	temp = []
	for i in posd.split('0'): #This will handle >=0
		if not staht:
			if i != '':
				staht = True
		if staht:
			temp.append(i)
	sigs += '0'.join(temp)
	while len(sigs) <= sigfigs:
		sigs += '0'
	return sigs[:sigfigs]

def tensFind(vl: str) -> int:
	"""Finds what power to raise it to"""
	if not '.' in vl:
		vl += '.0'
	front, end = vl.split('.')
	num = 0 #1-9
	if len(front) == 1:
		if front[0] == '0': #<0
			num = -1
			for i in end:
				if i == '0':
					num -= 1
	else: # >=10
		num = len(front) - 1
	return num

def scientificNotary(value: str, sigfigs: int = 3) -> str:
	"""Takes a non-SN number w/ units and converts it to SN"""

	val, units = value.split()
	if '/' in val:
		val = str(eval(val))

	exp = tensFind(val)
	sf = significantFinder(val, sigfigs)

	return f"{sf[0]}.{sf[1:]} * 10**{exp} {units}"
