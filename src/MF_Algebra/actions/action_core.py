from ..expressions.expression_core import Expression
from ..expressions.combiners.operations import Mul
from ..api import Write, FadeOut, TransformByGlyphMap, AnimationGroup, TransformMatchingTex
from ..utils import MF_Base, apply_addressmap, algebra_config, merge_dicts, merge_lists
from functools import wraps
from copy import deepcopy
from typing import Literal


class Action(MF_Base):
	introducer = Write
	introduce_kwargs = {'run_time':0.5, 'delay':0.5}
	remover = FadeOut
	remove_kwargs = {'run_time':0.5}
	auto_morph = True
	auto_resolve_kwargs = {}
	preaddress = ''
	label = '[default action label]'
	def __init__(self,
		introducer = None,
		remover = None,
		preaddress = '',
		extra_animations = [],
	):
		self.introducer = introducer or self.introducer
		self.remover = remover or self.remover
		self.preaddress = preaddress or self.preaddress
		self.extra_animations = extra_animations

	def get_output_expression(self, input_expression:Expression) -> Expression:
  		# define in subclasses
		return input_expression

	def get_addressmap(self, input_expression, **kwargs) -> list[list[str]]:
		# define in subclasses
		return [['', '']]
	
	def get_label(self) -> str:
		# define in subclasses
		return self.label

	def get_trigger_glyphs(self, input_expression) -> list[int]:
		# define one of these in subclasses
		return input_expression.get_glyphs_at_addresses(*self.get_trigger_addresses(input_expression))
	
	def get_trigger_addresses(self, input_expression) -> list[str]:
		# define one of these in subclasses
		return []


	### Animating ###

	def get_universal_glyphmap(self, expA, include_unmentioned=True):
		def process_entry(entry, expression:Expression):
			if isinstance(entry, str): # Address, such as '102()'
				return expression.get_glyphs_at_address(entry)
			elif isinstance(entry, type): # Class, such as Write
				return entry.__name__
			else: # Other, such as []
				return entry
		
		addressmap = self.get_addressmap(expA)
		expB = self.get_output_expression(expA)

		uv_glyphmap = [
			(
				process_entry(entry[0], expA),
				process_entry(entry[1], expB),
				deepcopy(entry[2]) if len(entry) > 2 else {} # deepcopy needed because dicts are mutable
			)
			for entry in addressmap
		]
		
		if include_unmentioned:
			mentionedA = merge_lists(*[entry[0] for entry in uv_glyphmap])
			unmentionedA = [i for i in range(len(expA)) if i not in mentionedA]
			mentionedB = merge_lists(*[entry[1] for entry in uv_glyphmap])
			unmentionedB = [j for j in range(len(expB)) if j not in mentionedB]
			assert len(unmentionedA) == len(unmentionedB), (
				'Lengths of unmentioned indices do not match. \n'
				f'{expA = } \n'
				f'{expB = } \n'
				f'{addressmap = } \n'
				f'{mentionedA = } \n'
				f'{mentionedB = } \n'
				f'{unmentionedA = } \n'
				f'{unmentionedB = } \n'
			)
			for i,j in zip(unmentionedA, unmentionedB):
				uv_glyphmap.append([[i],[j],{}])

		return uv_glyphmap

	def get_glyphmap(self, expA, expB, addressmap):
		glyphmap = [
			(
				expA.get_glyphs_at_address(entry[0]) if isinstance(entry[0], str) else entry[0],
				expB.get_glyphs_at_address(entry[1]) if isinstance(entry[1], str) else entry[1],
				deepcopy(entry[2]) if len(entry) > 2 else {} # deepcopy needed because dicts are mutable
			)
			for entry in addressmap
		]
		return glyphmap

	def get_animation(self, **base_kwargs):
		def animation(input_exp, output_exp=None, **kwargs):
			kwargs = merge_dicts(base_kwargs, kwargs)
			if output_exp is None:
				output_exp = self.get_output_expression(input_exp)
			addressmap = self.get_addressmap(input_exp)
			glyphmap = self.get_glyphmap(input_exp, output_exp, addressmap)
			def get_TBGM(input_exp, output_exp):
				return TransformByGlyphMap(
					input_exp.mob,
					output_exp.mob,  # pyright: ignore[reportCallIssue]
					*glyphmap,
					default_introducer = self.introducer,
					default_introducer_kwargs = self.introduce_kwargs,
					default_remover = self.remover,
					default_remover_kwargs = self.remove_kwargs,
					auto_morph = self.auto_morph,
					auto_resolve_kwargs = self.auto_resolve_kwargs,
					**kwargs
				)
			try:
				TBGM = get_TBGM(input_exp.copy(), output_exp.copy())
				assert not TBGM.show_indices
				TBGM = get_TBGM(input_exp, output_exp)
			except Exception as E:
				print('Warning: Action produced an invalid glyphmap. Falling back to TransformMatchingTex')
				print('Exception: ', E)
				print('Action: ', self)
				print('Input: ', input_exp)
				print('Output: ', output_exp)
				print('Addressmap: ', addressmap)
				print('Glyphmap: ', glyphmap)
				return TransformMatchingTex(input_exp.mob, output_exp.mob)
			if self.extra_animations:
				return AnimationGroup(TBGM, *self.extra_animations)
			else:
				return TBGM
		return animation

	def __call__(self, expr1, expr2=None, **kwargs):
		return self.get_animation(**kwargs)(expr1, expr2)


	### Modifiers ###

	def pread(self, *addresses, **kwargs):
		self = self.copy()
		if len(addresses) == 0:
			return self
		elif len(addresses) == 1:
			self.preaddress = addresses[0] + self.preaddress
			return self
		else:
			from .parallel import ParallelAction
			return ParallelAction(*[self.pread(ad) for ad in addresses], **kwargs)

	def left(self, **kwargs):
		return self.pread('0', **kwargs)

	def right(self, **kwargs):
		return self.pread('1', **kwargs)

	def both(self, number_of_children=2, **kwargs):
		# Intended to turn an action on an expression into an action done to both sides of an equation.
		# Also good for doing something to both numerator and denominator and stuff like that.
		# Can be passed a number to apply to more than 2 children for, say, a triple equation or inequality.
		return self.pread(*[str(i) for i in range(number_of_children)], **kwargs)

	def __matmul__(self, address):
		if isinstance(address, str):
			return self.pread(address)
		elif isinstance(address, (list, tuple, set)):
			return self.pread(*address)
		else:
			return NotImplemented


	### Combinations ###

	def create_parallel(self, other):
		from .parallel import ParallelAction
		if isinstance(other, ParallelAction):
			return ParallelAction(self, *other.actions)
		elif isinstance(other, Action):
			return ParallelAction(self, other)
		else:
			raise ValueError("Can only use |,+ with other ParallelAction or Action")

	def __or__(self, other):
		return self.create_parallel(other)
	
	def __add__(self, other):
		return self.create_parallel(other)


	### Decorators ###

	@staticmethod
	def preaddressfunc(func):
		@wraps(func)
		def wrapper(action, expr, *args, **kwargs):
			expr = expr.copy()
			preaddress = kwargs.get('preaddress', '') or action.preaddress
			active_part = expr.get_subex(preaddress)
			result = func(action, active_part)
			output_expression = expr.substitute_at_address(result, preaddress)
			output_expression.reset_parentheses() # This needs a rethink
			return output_expression
		return wrapper

	@staticmethod
	def autokwargmap(getmap):
		@wraps(getmap)
		def wrapper(action, expr, *args, **kwargs):
			addressmap = getmap(action, expr, *args, **kwargs)
			for i,entry in enumerate(addressmap):
				if entry[0] == [] and (len(entry) == 2 or entry[2] == {}):
					addressmap[i] = [entry[0], entry[1], action.introduce_kwargs]
				elif entry[1] == [] and (len(entry) == 2 or entry[2] == {}):
					addressmap[i] = [entry[0], entry[1], action.remove_kwargs]
			return addressmap
		return wrapper

	@staticmethod
	def preaddressmap(getmap):
		@wraps(getmap)
		def wrapper(action, expr, *args, **kwargs):
			expr = expr.copy()
			preaddress = kwargs.get('preaddress', '') or action.preaddress
			active_part = expr.get_subex('') # Whether this should happen is key, TODO investigate
			addressmap = getmap(action, active_part, *args, **kwargs)
			if preaddress:
				for entry in addressmap:
					for i, ad in enumerate(entry):
						if isinstance(ad, str):
							entry[i] = preaddress + ad
			return addressmap
		return wrapper

	@staticmethod
	def autoparenmap(getmap, mode: Literal[None, 'none', 'stupid', 'smart'] = None):
		@wraps(getmap)
		def wrapper(action, expr, *args, **kwargs):
			if mode is None:
				mode_ = algebra_config['autoparenmap_mode'] # needs a different var name for function to set internally
			else:
				mode_ = mode
			addressmap = list(getmap(action, expr, *args, **kwargs))
			in_expr = expr.copy()
			out_expr = action.copy().get_output_expression(expr)
			if mode_ == 'none':
				return addressmap
			elif mode_ == 'stupid':
				for in_add in in_expr.get_all_addresses():
					if in_expr.get_subex(in_add).parentheses:
						addressmap.append([in_add+'()', [], Action.remove_kwargs])
					for entry in addressmap:
						if entry[0] == in_add:
							entry[0] = entry[0] + '_'
				for out_add in out_expr.get_all_addresses():
					if out_expr.get_subex(out_add).parentheses:
						addressmap.append([[], out_add+'()', Action.introduce_kwargs])
					for entry in addressmap:
						if entry[1] == out_add:
							entry[1] = entry[1] + '_'
				return addressmap
			elif mode_ == 'smart':
				raise NotImplementedError
		return wrapper

	@staticmethod
	def autoopmap(getmap, ops_to_check=(Mul,)):

		@wraps(getmap)
		def wrapper(action, expr:Expression, *args, **kwargs):

			addressmap = list(getmap(action, expr, *args, **kwargs))
			in_ads = [entry[0] for entry in addressmap]
			out_ads = [entry[1] for entry in addressmap]

			in_expr, out_expr = expr, action.get_output_expression(expr)
			in_op_ads = in_expr.get_all_addresses_of_type(ops_to_check)
			out_op_ads = out_expr.get_all_addresses_of_type(ops_to_check)

			for ad in in_op_ads:
				
				if any(ad + op in in_ads for op in '+-*/^=<>,'):
					# If op explicitly handled, abort
					continue

				targets = apply_addressmap(ad, addressmap)

				if targets is None or len(targets) != 1:
					# Ambiguous addressmap, just fade out
					addressmap.append( [ad + '+', [], Action.remove_kwargs] )
				
				# elif len(targets) == 0:
				# 	pass #idk what im doing

				else:
					# Matching address found
					target = targets.pop()
					in_len = in_expr.get_subex(ad).symbol_glyph_length

					if target in out_op_ads:
						# Matching address is also a checked type (??)
						out_op_ads.remove(target)
						out_len = out_expr.get_subex(target).symbol_glyph_length
					else:
						# Idk I'm a bit confused here
						continue

					if in_len and out_len:
						# Both are checked type and have op glyphs, map to each other
						addressmap.append( [ad + '+', target + '+'] )
					
					elif in_len and not out_len:
						# Fade out glyph
						addressmap.append( [ad + '+', [], Action.remove_kwargs])
					
					elif not in_len and out_len:
						# Fade in glyph
						addressmap.append( [[], target + '+', Action.introduce_kwargs])
					
					else:
						# Neither has glyph so ignore
						pass
			
			for ad in out_op_ads:

				if any(ad + op in out_ads for op in '+-*/^=<>,'):
					continue

				targets = apply_addressmap(ad, addressmap, reverse=True)

				if targets is None or len(targets) != 1:
					addressmap.append( [[], ad + '+', Action.introduce_kwargs] )
				
				else:
					raise Exception('This case should have already been caught in the in_op_ads loop.')
			
			return addressmap

		return wrapper


	get_output_expression_decorators = (
		preaddressfunc,
	)
	get_addressmap_decorators = (
		preaddressmap,
		autokwargmap,
		autoparenmap,
		# autoopmap
	)

	def __init_subclass__(cls):
		# TODO Refactor this shit once and for all. Just use different method names instead of this silliness.
		# Micropython does not support __init_subclass__ so it's gotta go
		super().__init_subclass__()

		func = cls.get_output_expression
		original = getattr(func, '_original', func)
		func = original
		for deco in cls.get_output_expression_decorators:
			func = deco(func)
		func._original = original
		cls.get_output_expression = func

		func = cls.get_addressmap
		original = getattr(func, '_original', func)
		func = original
		for deco in cls.get_addressmap_decorators:
			func = deco(func)
		func._original = original
		cls.get_addressmap = func


	### Utilities ###

	def __repr__(self):
		max_length = 50
		string = type(self).__name__ + '(' + self.preaddress + ')'
		if len(string) > max_length:
			string = string[:max_length-3] + '...'
		return string
	
	def hash_key(self):
		return (self.__class__, self.preaddress)



class IncompatibleExpression(Exception):
	pass



