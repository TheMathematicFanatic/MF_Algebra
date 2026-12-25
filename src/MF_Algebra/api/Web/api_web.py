import js
from ..api_core import MobHolderBase
import sys
import math
import asyncio
from ...utils.config import algebra_config
algebra_config.update({
	'global_mob_scale': 1,
	'default_color': '#000000',
	'autoparenmap_mode': 'stupid'
})


if sys.implementation.name == 'micropython':
	from jsffi import to_js, JsProxy
	def js_obj(py:dict|list|tuple):
		from ..micropython_compatibility import convert_keys
		return to_js(convert_keys(py)) 

elif sys.implementation.name == 'cpython' and sys.platform == 'emscripten':
	from pyodide.ffi import to_js, JsProxy
	def js_obj(py:dict|list|tuple):
		return to_js(py, dict_converter=js.Object.fromEntries)

else:
	raise ImportError('Something has gone wrong here, the web api should only activate in either pyodide or micropython.')


from mfa_web import Stage, Player, RenderedExpression, buildStep, gsap




# class Glyph:
# 	def __init__(self, element, character=None):
# 		self.element = element
# 		self.character = character

# 	def set_color(self, color):
# 		self.element.style.fill = color
# 		self.element.style.stroke = color
# 		return self

# 	def __repr__(self):
# 		return f'Glyph({self.character})'



class VGroup:
	def __init__(self, *items):
		self.items = list(items)
	
	def set_color(self, color):
		for item in self:
			item.set_color(color)
		return self
	
	def __getitem__(self, key):
		if isinstance(key, slice):
			return VGroup(*self.items[key])
		return self.items[key]
	
	def __iter__(self):
		return iter(self.items)
	
	def __len__(self):
		return len(self.items)
	
	def add(self, *items):
		self.items += list(items)
		return self

	def shift(self, vector): pass
	def move_to(self, vector): pass
	def scale(self, scalar): pass




# class Tex(VGroup):
# 	def __init__(self, latex, display=True):
# 		self.container = js.MathJax.tex2svg(latex, js_obj({"display": display}))
# 		svg = self.container.querySelector("svg")
# 		flattened = js.mathjaxFlatten(svg)
# 		for warning in flattened.warnings:
# 			print(f"Warning - Glyph at {warning.at}: {warning.why}")
# 		glyphs = [Glyph(s.el, s.ch) for s in flattened]
# 		super().__init__(*glyphs)
# 		self.glyphs = self.items
	




# MobHolder, will behave like a mobject
class MobHolder(MobHolderBase):
	@classmethod
	def get_mob_from_expression(cls, exp) -> JsProxy:
		latex = str(exp)
		mob = RenderedExpression.new(latex)
		mob.scale(algebra_config['global_mob_scale'])
		return mob

	def __getitem__(self, key):
		return self.mobject.glyphs[key]

	def set_colors_by_glyph(self, glyph_color_dict):
		self.mobject.setColors(js_obj(glyph_color_dict))
		return self
	
	def __len__(self):
		return self.mobject.glyphs.length


class Scene:
	def __init__(self, dom_element=None):
		if dom_element is None:
			dom_element = js.document.createElement('div')
			js.document.body.appendChild(dom_element)
		self.dom_element = dom_element
		self.stage = Stage.new(dom_element)
		self.player = Player.new()
		self.mobjects = []
	
	def add(self, *mobjects):
		for mob in mobjects:
			mob = mob.container
			if mob not in self.mobjects:
				self.mobjects.append(mob)
		return self

	def remove(self, *mobjects):
		for mob in mobjects:
			if mob in self.mobjects:
				self.mobjects.remove(mob)
		return self

	def clear(self):
		self.mobjects = []
		return self

	def wait(self, time):
		self.player.wait(time)
		return self

	def play(self, *animations, run_time=None, **kwargs):
		anim = AnimationGroup(*animations, run_time=run_time, **kwargs)
		self.player.add(anim.gsap_timeline)
		self.player.play()





def blank_class():
	class blank:
		def __init__(self, label=None, *args, **kwargs):
			self.label = label
		
		def __repr__(self):
			return self.label
		
		def __str__(self):
			return self.label

		def __getattr__(self, name):
			return None
	return blank



class Animation:
	def __init__(self, gsap_timeline, run_time=None):
		self.gsap_timeline = gsap_timeline
		if run_time is not None:
			gsap_timeline.duration(run_time)

class AnimationGroup(Animation):
	def __init__(self, *animations, lag_ratio=0, **kwargs):
		parent_timeline = gsap.timeline()
		for anim in animations:
			percent_overlap = '<' + str(lag_ratio * 100) + '%'
			parent_timeline.add(anim.gsap_timeline, percent_overlap)
		super().__init__(parent_timeline, **kwargs)


class FadeIn(Animation): pass

class FadeOut(Animation): pass

class Write(Animation): pass

class Create(Animation): pass

class Uncreate(Animation): pass

class TransformByGlyphMap(Animation):
	# This guy's just gonna hold the data but then the scene is going to turn it into the buildStep
	def __init__(self, mobA, mobB, glyphmap):
		self.mobA = mobA
		self.mobB = mobB
		self.glyphmap = glyphmap

class TransformMatchingTex(Animation): pass




class numpy_like_array(list):
	def __mul__(self, other):
		return numpy_like_array([element*other for element in self])
	def __add__(self, other):
		return numpy_like_array([a+b for a,b in zip(self, other)])


UP = numpy_like_array([0, 1, 0])
DOWN = numpy_like_array([0, -1, 0])
LEFT = numpy_like_array([-1, 0, 0])
RIGHT = numpy_like_array([1, 0, 0])
PI = math.pi
TAU = 2*math.pi






class GSAPScene(Scene):
	def __init__(self, *args, **kwargs):
		from ...timelines import Timeline
		self.timeline = Timeline()
		super().__init__(*args, **kwargs)

	def add_expression(self, exp):
		self.timeline >> exp
		exp = self.timeline.expressions[-1]
		self.stage.adopt(exp.mob)
		write_anim = Animation(buildStep(
			self.stage,
			None,
			exp.mob,
			js_obj([['Write', list(range(len(exp))), {}]])
		))
		self.play(write_anim)

	def add_action(self, act, waittime=0.25):
		self.timeline >> act
		expA = self.timeline.expressions[-2]
		expB = self.timeline.expressions[-1]
		self.stage.adopt(expB.mob)
		anim = Animation(buildStep(
			self.stage,
			expA.mob,
			expB.mob,
			js_obj(act.get_universal_glyphmap(expA))
		))
		self.play(anim)
		if waittime:
			self.wait(waittime)

	def add_timeline(self, timeline):
		timeline = self.timeline.expressions[-1] >> timeline
		for act in timeline.actions:
			if act is not None:
				self.add_action(act)

	def __rshift__(self, obj):
		from ...expressions import Expression
		from ...actions import Action
		from ...timelines import Timeline
		from ...utils.type_fixing import Smarten
		obj = Smarten(obj)
		if isinstance(obj, Expression):
			self.add_expression(obj)
		elif isinstance(obj, Action):
			self.add_action(obj)
		elif isinstance(obj, Timeline):
			self.add_timeline(obj)
		else:
			print('Uh oh you cannot do that')
		return self






WIDGETS = {}

def widget(cls):
	WIDGETS.idk

class Widget:
	pass




def mount_sequence(host, script):
	import textwrap
	scene = GSAPScene(host)
	namespace = {'scene': scene}
	exec('from MF_Algebra import *', namespace)   # the script gets MFA's names, like the playground prompt
	exec(textwrap.dedent(script), namespace)      # run the teacher's code with `scene` in it
	return scene
