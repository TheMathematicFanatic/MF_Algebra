import js
from ..api_core import MobHolderBase
import sys
import math
import asyncio
from ...utils.config import algebra_config
algebra_config.update({
	'global_mob_scale': 1,
	'default_color': '#000000'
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


from mfa_web import Stage, Player, RenderedExpression, buildStep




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
		pass

	def play(self, *animations, run_time=1, **kwargs):
		pass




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



Animation = blank_class()

class AnimationGroup(Animation): pass

class FadeIn(Animation): pass

class FadeOut(Animation): pass

class Write(Animation): pass

class Create(Animation): pass

class Uncreate(Animation): pass

class TransformByGlyphMap(Animation): pass

class TransformMatchingTex(Animation): pass




class numpy_like_array(list):
	def __mul__(self, other):
		return numpy_like_array([element*other for element in self])


UP = numpy_like_array([0, 1, 0])
DOWN = numpy_like_array([0, -1, 0])
LEFT = numpy_like_array([-1, 0, 0])
RIGHT = numpy_like_array([1, 0, 0])
PI = math.pi
TAU = 2*math.pi










