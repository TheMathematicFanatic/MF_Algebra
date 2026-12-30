from ..expressions.expression_core import Expression
from ..api import Write, FadeOut, TransformByGlyphMap
from ..utils import MF_Base, apply_addressmap, algebra_config, merge_dicts, merge_lists, Smarten
from copy import deepcopy



class Action(MF_Base):
	introducer = Write
	introducer_kwargs = {'run_time':0.5, 'delay':0.5}
	remover = FadeOut # Maybe all these should be on algebra_config? idk
	remover_kwargs = {'run_time':0.5}
	auto_resolve = True
	auto_resolve_kwargs = {}
	label:str = '[default action label]'
	def __init__(self, label = None):
		self.preaddress:str = ''
		self._input_expression:Expression|None = None
		self._output_expression:Expression|None = None
		self._addressmap:list|None = None
		self._glyphmap:list|None = None
		if label is not None:
			self.label = label

	def accept_input(self, input_expression:Expression):
		self._input_expression = Smarten(input_expression)
		self.reset_caches()
		return self

	@property
	def input_expression(self):
		if self._input_expression is None:
			raise ValueError(f'Action {self} has not yet accepted an input and so its input cannot be called')
		return self._input_expression

	def reset_caches(self, include_input=False, include_output=True, include_addressmap=True, include_glyphmap=True):
		if include_input: self._input_expression = None
		if include_output: self._output_expression = None
		if include_addressmap: self._addressmap = None
		if include_glyphmap: self._glyphmap = None
		return self



	@property
	def output_expression(self) -> Expression:
		if self._output_expression is None:
			in_exp = self.input_expression
			self._output_expression = self.wrapped_get_output_expression(in_exp)
		return self._output_expression

	def get_output_expression(self, input_expression:Expression) -> Expression:
		raise NotImplementedError

	def wrapped_get_output_expression(self, input_expression:Expression) -> Expression:
		get_out_func = self.__class__.get_output_expression
		for deco in self.get_output_expression_decorators:
			get_out_func = deco(get_out_func)
		return get_out_func(self, input_expression)

	@staticmethod
	def preaddress_get_output_expression(func):
		def wrapper(act:Action, in_exp:Expression):
			exp = in_exp.copy()
			pread = act.preaddress
			active_part = exp.get_subex(pread)
			result = func(act, active_part)
			out_exp = exp.substitute_at_address(result, pread)
			return out_exp
		return wrapper

	get_output_expression_decorators = (
		preaddress_get_output_expression,
	)



	@property 
	def addressmap(self) -> list:
		if self._addressmap is None:
			in_exp = self.input_expression
			out_exp = self.output_expression
			self._addressmap = self.wrapped_get_addressmap(in_exp, out_exp)
		return self._addressmap

	def get_addressmap(self, input_expression:Expression, output_expression:Expression) -> list:
		raise NotImplementedError

	def wrapped_get_addressmap(self, input_expression:Expression, output_expression:Expression) -> list:
		get_admap_func = self.__class__.get_addressmap
		for deco in self.get_addressmap_decorators:
			get_admap_func = deco(get_admap_func)
		return get_admap_func(self, input_expression, output_expression)

	@staticmethod
	def preaddress_get_addressmap(func):
		def wrapper(act:Action, in_exp:Expression, out_exp:Expression):
			pread = act.preaddress
			active_in = in_exp.get_subex(pread)
			active_out = out_exp.get_subex(pread)
			admap = func(act, active_in, active_out)
			for entry in admap:
				for i, ad in enumerate(entry):
					if isinstance(ad, str):
						entry[i] = pread + ad
			return admap
		return wrapper
	
	@staticmethod
	def autoparen_get_addressmap(func):
		from ..utils.addresses import apply_addressmap
		def wrapper(act:Action, in_exp:Expression, out_exp:Expression):
			admap = func(act, in_exp, out_exp)
			in_paren_ads = in_exp.get_all_addresses_with_paren()
			out_paren_ads = out_exp.get_all_addresses_with_paren()
			for in_ad in in_paren_ads:
				out_ad = apply_addressmap(in_ad, admap)
				if out_ad is None or out_ad not in out_paren_ads:
					admap.append([in_ad+'()', []])
					for entry in admap:
						if entry[0] == in_ad:
							entry[0] += '_'
			for out_ad in out_paren_ads:
				in_ad = apply_addressmap(out_ad, admap, reverse=True)
				if in_ad is None or in_ad not in in_paren_ads:
					admap.append([[], out_ad+'()'])
					for entry in admap:
						if entry[1] == out_ad:
							entry[1] += '_'
			return admap
		return wrapper

	@staticmethod
	def autoop_get_addressmap(func):
		from ..utils.addresses import apply_addressmap
		from ..expressions.combiners import Combiner
		def wrapper(act:Action, in_exp:Expression, out_exp:Expression):
			admap = func(act, in_exp, out_exp)
			address_dict = {in_ad: apply_addressmap(in_ad, admap) for in_ad in in_exp.get_all_addresses()}
			for in_ad, out_ad_set in address_dict.items():
				for out_ad in out_ad_set:
					in_subex = in_exp.get_subex(in_ad, permissive=True)
					out_subex = out_exp.get_subex(out_ad, permissive=True)
					if all([
						isinstance(in_subex, Combiner), isinstance(out_subex, Combiner),
						getattr(in_subex, 'mode', None) != getattr(out_subex, 'mode', None)
					]):
						admap.append([in_ad+'*', out_ad+'*'])
			return admap
		return wrapper

	get_addressmap_decorators = (
		preaddress_get_addressmap,
		autoparen_get_addressmap,
		# autoop_get_addressmap,
	)



	@property 
	def glyphmap(self) -> list:
		if self._glyphmap is None:
			in_exp = self.input_expression
			out_exp = self.output_expression
			admap = self.addressmap
			self._glyphmap = self.wrapped_get_glyphmap(in_exp, out_exp, admap)
		return self._glyphmap

	def get_glyphmap(self, input_expression:Expression, output_expression:Expression, addressmap:list, include_unmentioned=True) -> list:
		def process_entry(entry, expression:Expression):
			if isinstance(entry, str): # Address, such as '102()'
				return expression.get_glyphs_at_address(entry)
			elif isinstance(entry, type): # Class, such as Write
				return entry.__name__
			else: # Other, such as []
				return entry
		glyphmap = [
			[
				process_entry(entry[0], input_expression),
				process_entry(entry[1], output_expression),
				deepcopy(entry[2]) if len(entry) > 2 else {} # deepcopy needed because dicts are mutable
			]
			for entry in addressmap
		]
		if include_unmentioned:
			mentionedA = merge_lists(*[entry[0] for entry in glyphmap])
			unmentionedA = [i for i in range(len(input_expression)) if i not in mentionedA]
			mentionedB = merge_lists(*[entry[1] for entry in glyphmap])
			unmentionedB = [j for j in range(len(output_expression)) if j not in mentionedB]
			assert len(unmentionedA) == len(unmentionedB), (
				'Lengths of unmentioned indices do not match. \n'
				f'{input_expression = } \n'
				f'{output_expression = } \n'
				f'{addressmap = } \n'
				f'{mentionedA = } \n'
				f'{mentionedB = } \n'
				f'{unmentionedA = } \n'
				f'{unmentionedB = } \n'
			)
			for i,j in zip(unmentionedA, unmentionedB):
				glyphmap.append([[i],[j],{}])
		return glyphmap

	def wrapped_get_glyphmap(self, input_expression:Expression, output_expression:Expression, addressmap:list, include_unmentioned=True) -> list:
		get_glyphmap_func = self.__class__.get_glyphmap
		for deco in self.get_glyphmap_decorators:
			get_glyphmap_func = deco(get_glyphmap_func)
		return get_glyphmap_func(self, input_expression, output_expression, addressmap, include_unmentioned=True)

	@staticmethod
	def autokwarg_get_glyphmap(func):
		# I don't think we have to do this actually because TBGM does it automatically, right?
		# Maybe we should though so we don't have to implement that feature in every TBGM
		# Harmless to MF_Tools' TBGM.
		# Unsure if this should decorate addressmap or glyphmap
		def wrapper(act:Action, in_exp:Expression, out_exp:Expression, admap:list, **kwargs):
			glyphmap = func(act, in_exp, out_exp, admap, **kwargs)
			for i,entry in enumerate(glyphmap):
				if entry[0] == [] and entry[1] != [] and entry[2] == {}:
					glyphmap[i][2] = act.introducer_kwargs
				if entry[0] != [] and entry[1] == [] and entry[2] == {}:
					glyphmap[i][2] = act.remover_kwargs
			return glyphmap
		return wrapper

	get_glyphmap_decorators = (
		autokwarg_get_glyphmap,
	)



	def get_animation(self, **kwargs):
		return TransformByGlyphMap(
			self.input_expression.mob,
			self.output_expression.mob,
			*self.glyphmap,
			default_introducer = self.introducer,
			default_introducer_kwargs = self.introducer_kwargs,
			default_remover = self.remover,
			default_remover_kwargs = self.remover_kwargs,
			auto_morph = self.auto_resolve,
			auto_resolve_kwargs = self.auto_resolve_kwargs,
			**kwargs
		)



	def pread(self, *addresses):
		if len(addresses) == 0:
			return self
		elif len(addresses) == 1:
			self.preaddress = addresses[0] + self.preaddress
			return self
		else:
			from .parallel import ParallelAction
			return ParallelAction(*[self.pread(ad) for ad in addresses])

	def left(self):
		return self.pread('0')

	def right(self):
		return self.pread('1')

	def both(self, num_children=2):
		return self.pread(*[str(a) for a in range(num_children)])



	def create_parallel(self, other):
		from .parallel import ParallelAction
		if isinstance(other, Action):
			return ParallelAction(self, other)
		elif isinstance(ParallelAction):
			return ParallelAction(self, *other.actions)
		else:
			return NotImplemented

	def get_label(self):
		return self.label

	def get_trigger_addresses(self):
		return [self.preaddress]

	def get_trigger_glyphs(self):
		in_exp = self.input_expression
		addresses = self.get_trigger_addresses(in_exp)
		glyphs = in_exp.get_glyphs_at_addresses(*addresses)
		return glyphs



	def __call__(self, exp:Expression):
		return self.wrapped_get_output_expression(exp)

	def __xor__(self, exp:Expression):
		return self.wrapped_get_output_expression(exp)

	def __matmul__(self, address):
		if isinstance(address, str):
			return self.pread(address)
		elif isinstance(address, (tuple, list, set)):
			return self.pread(*address)
		else:
			return NotImplemented

	def __or__(self, other):
		return self.create_parallel(other)

	def __repr__(self):
		return self.__class__.__name__

	def hash_key(self):
		return (self.__class__, self.preaddress)






class IncompatibleExpression(Exception):
	pass

