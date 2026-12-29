from ..utils import MF_Base, Smarten, algebra_config
from functools import wraps


class Expression(MF_Base):
	parentheses = False
	paren_symbols = ('(',')')
	color = None
	def __init__(self, *children):
		self.children = list(map(Smarten,children))
		self.reset_caches() # Wasteful to recurse?
		if algebra_config['auto_parentheses']:
			self.auto_parentheses()
		if self in algebra_config['always_color'].keys():
			self.color = algebra_config['always_color'][self]

	def reset_caches(self):
		self._mob = None
		self._glyph_count = None
		for child in self.children:
			child.reset_caches() # Why are we even doing this?
		return self


	### Mobject ###

	@property
	def mob(self):
		if self._mob is None:
			self.init_mob()
		return self._mob.mobject

	def init_mob(self):
		from ..api import MobHolder
		self._mob = MobHolder(self)
		self.init_mob_colors()

	def init_mob_colors(self):
		if self.color:
			self.set_color(self.color)
		else:
			self.set_color(algebra_config['default_color'], set_attribute=False)
			self.set_color_by_subex(algebra_config['always_color'])
			self.set_color_by_children()

	def __getitem__(self, key):
		# Returns a VGroup of the glyphs at the given addresses
		# Or if key is an Expression, returns the glyphs of that subexpression!
		from ..api import VGroup
		result = VGroup()
		if isinstance(key, int):
			result.add(*self[Smarten(key)])
		elif isinstance(key, str):
			result.add(*[self.mob[g] for g in self.get_glyphs_at_address(key)])
		elif isinstance(key, (list, tuple)):
			for k in key:
				result.add(*self[k])
		elif isinstance(key, Expression):
			for ad in self.get_addresses_of_subex(key):
				if not key.parentheses:
					ad += '_'
				result.add(*self[ad])
		else:
			raise ValueError(f"Invalid key: {key}")
		return result


	### Glyphs ###

	@property
	def glyph_count(self):
		# Set this value in subclasses so as not to need to render latex
		if self._glyph_count is None:
			self.init_glyph_count()
		return self._glyph_count

	def init_glyph_count(self):
		if algebra_config['fast_glyph_count']:
			try:
				gc = self.get_glyph_count()
				assert isinstance(gc, int)
				self._glyph_count = gc
				return
			except (NotImplementedError, AssertionError, AttributeError, ValueError):
				pass
		gc = self.get_glyph_count_from_mob()
		self._glyph_count = gc

	def get_glyph_count(self):
		# Guesses the number of glyphs in the expression, from a formula for the subclass.
		# Override in subclasses
		raise NotImplementedError

	def get_glyph_count_from_mob(self):
		return len(self.mob)

	special_character_to_glyph_method_dict = {
		# Class dictionary mapping special characters to methods
		# When a character is seen in an address, the corresponding method is called
		# Subclasses can add entries to this dictionary
		'(': 'get_left_paren_glyphs',
		')': 'get_right_paren_glyphs',
		'_': 'get_exp_glyphs_without_parentheses',
		'#': 'get_glyphs_at_all_children', # This would be a cool idea, so 10#1 is equivalent to 1001,1011,1021 or whatever
	}

	def get_glyphs_at_address(self, address):
		# Returns the list of glyph indices at the given address
		if len(address) == 0:
			return list(range(self.glyph_count))

		addigit = address[0]
		remainder = address[1:]
		result = []

		if addigit == '!': # This can't be caught in the dictionary because it needs to use remainder
			return self.get_glyphs_except(remainder)

		if addigit in self.special_character_to_glyph_method_dict:
			glyph_method = getattr(self, self.special_character_to_glyph_method_dict[addigit])
			result += glyph_method()
			if remainder:
				result += self.get_glyphs_at_address(remainder)
			return sorted(list(set(result)))

		else:
			try:
				digit = int(addigit)
				child_glyphs = self.get_glyphs_at_addigit(digit)
				if len(child_glyphs) == 0:
					return []
				child = self.children[digit]
				glyphs_within_child = child.get_glyphs_at_address(remainder)
				shift_value = child_glyphs[0]
				result = [glyph + shift_value for glyph in glyphs_within_child] # This is where it goes wrong for apply_func_(abs_val)
				return sorted(list(set(result)))
			except:
				raise ValueError(f"Invalid address: {address}")

	def get_glyphs(self, address):
		return self.get_glyphs_at_address(address)

	def get_glyphs_at_addresses(self, *addresses):
		result = []
		for address in addresses:
			result += self.get_glyphs_at_address(address)
		return sorted(list(set(result)))

	def get_left_paren_glyphs(self):
		if not self.parentheses:
			return []
		start = 0
		end = start + self.paren_length()
		return list(range(start, end))

	def get_right_paren_glyphs(self):
		if not self.parentheses:
			return []
		end = self.glyph_count
		start = end - self.paren_length()
		return list(range(start, end))

	def get_exp_glyphs_without_parentheses(self):
		start = 0
		end = self.glyph_count
		if self.parentheses:
			start += self.paren_length()
			end -= self.paren_length()
		return list(range(start, end))

	def get_glyphs_except(self, address):
		return sorted(list(
			set(range(self.glyph_count)) -
			set(self.get_glyphs_at_address(address))
			))

	def __len__(self):
		return self.glyph_count

	def get_glyphs_at_addigit(self, addigit:int):
		raise NotImplementedError #Implement in subclasses


	### Addresses ###

	def get_all_addresses(self):
		# Returns the addresses of all subexpressions
		addresses = ['']
		for n in range(len(self.children)):
			for child_address in self.children[n].get_all_addresses():
				addresses.append(str(n)+child_address)
		return sorted(list(set(addresses)))

	def get_all_addresses_with_condition(self, condition):
		result = set()
		for address in self.get_all_addresses():
			if condition(self.get_subex(address)):
				result |= {address}
		return sorted(list(result))

	def get_all_leaf_addresses(self):
		return self.get_all_addresses_with_condition(
			lambda subex: not subex.children
		)

	def get_all_nonleaf_addresses(self):
		return self.get_all_addresses_with_condition(
			lambda subex: subex.children
		)

	def get_all_twig_addresses(self):
		return self.get_all_addresses_with_condition(
			lambda subex: subex.children and all(
				not child.children or child.is_function()
				for child in subex.children
			)
		)

	def get_all_addresses_of_type(self, expression_type):
		return self.get_all_addresses_with_condition(
			lambda subex: isinstance(subex, expression_type)
		)

	def get_addresses_of_subex(self, target_subex):
		return self.get_all_addresses_with_condition(
			lambda subex: subex == target_subex
		)

	def get_all_addresses_with_paren(self):
		return self.get_all_addresses_with_condition(
			lambda subex: subex.parentheses
		)


	### Subexpressions ###

	def get_subex_at_address(self, address_string, permissive=False):
		# Returns the Expression object corresponding to the subexpression at the given address.
		if address_string == '':
			return self
		elif int(address_string[0]) < len(self.children):
			return self.children[int(address_string[0])].get_subex(address_string[1:])
		else:
			if permissive:
				return self
			else:
				raise IndexError(f"No subexpression of {self} at address {address_string} .")

	def get_subex(self, address_string, **kwargs):
		return self.get_subex_at_address(address_string, **kwargs)

	def get_subexes_at_addresses(self, *addresses, **kwargs):
		return {self.get_subex(ad, **kwargs) for ad in addresses}

	def get_all_subexpressions_with_condition(self, condition):
		result = set()
		for address in self.get_all_addresses():
			if condition(subex := self.get_subex(address)):
				result |= {subex}
		return result

	def get_all_subexpressions(self):
		return self.get_all_subexpressions_with_condition(lambda subex: True)

	def get_all_subexpressions_of_type(self, expression_type):
		return self.get_all_subexpressions_with_condition(lambda subex: isinstance(subex, expression_type))

	def get_all_numbers(self):
		from .numbers.number import Number
		return self.get_all_subexpressions_of_type(Number)

	def get_all_variables(self):
		# Doing it this way so as to catch subscripted variables and not their parent
		if self.is_variable():
			return {self}
		results = set()
		for child in self.children:
			if child.is_variable():
				results |= {child}
			else:
				results |= child.get_all_variables()
		return results

	def get_all_leaves(self):
		return self.get_subexes_at_addresses(*self.get_all_leaf_addresses())

	def get_all_subex_with_paren(self):
		return self.get_all_subexpressions_with_condition(lambda subex: subex.parentheses)

	@property
	def left(self):
		return self.children[0]

	@property
	def right(self):
		return self.children[1]


	### Operations ###

	def __neg__(self):
		from .combiners.operations import Negative
		return Negative(self)

	def __add__(self, other):
		from .combiners.operations import Add
		return Add(self, other)

	def __radd__(self, other):
		from .combiners.operations import Add
		return Add(other, self)

	def __sub__(self, other):
		from .combiners.operations import Sub
		return Sub(self, other)

	def __rsub__(self, other):
		from .combiners.operations import Sub
		return Sub(other, self)

	def __mul__(self, other):
		from .combiners.operations import Mul
		return Mul(self, other)

	def __rmul__(self, other):
		from .combiners.operations import Mul
		return Mul(other, self)

	def __truediv__(self, other):
		from .combiners.operations import Div
		return Div(self, other)

	def __rtruediv__(self, other):
		from .combiners.operations import Div
		return Div(other, self)

	def __pow__(self, other):
		from .combiners.operations import Pow
		return Pow(self, other)

	def __rpow__(self, other):
		from .combiners.operations import Pow
		return Pow(other, self)

	def __and__(self, other):
		from .combiners.relations import Equation
		return Equation(self, other)

	def __rand__(self, other):
		from .combiners.relations import Equation
		return Equation(other, self)

	def __or__(self, other):
		from .combiners.relations import Equation
		return Equation(self, other)

	def __ror__(self, other):
		from .combiners.relations import Equation
		return Equation(other, self)

	def __lt__(self, other):
		from .combiners.relations import LessThan
		return LessThan(self, other)

	def __le__(self, other):
		other = Smarten(other)
		if not isinstance(other, Expression):
			return super().__le__(other)
		from .combiners.relations import LessThanOrEqualTo
		return LessThanOrEqualTo(self, other)

	def __gt__(self, other):
		from .combiners.relations import GreaterThan
		return GreaterThan(self, other)

	def __ge__(self, other):
		other = Smarten(other)
		if not isinstance(other, Expression):
			return super().__ge__(other)
		from .combiners.relations import GreaterThanOrEqualTo
		return GreaterThanOrEqualTo(self, other)

	def __matmul__(self, other):
		if isinstance(other, dict):
			return self.substitute(other)
		other = Smarten(other)
		if self.is_function() and other.is_function():
			from .functions.functions import Composition
			return Composition(self, other)
		else:
			raise ValueError(f'Cannot compose expressions that are not both functions: {self} and {other}')


	### Parentheses ###

	def give_parentheses(self, parentheses=True, symbols=None):
		change = parentheses - self.parentheses
		if change or symbols:
			self.reset_caches()
			self.parentheses = parentheses
			if symbols:
				self.paren_symbols = symbols
		return self

	def clear_all_parentheses(self):
		for child in self.children:
			child.clear_all_parentheses()
		self.give_parentheses(False)
		return self

	def auto_parentheses(self):
		for child in self.children:
			child.auto_parentheses()
		return self

	def reset_parentheses(self):
		self.clear_all_parentheses()
		self.auto_parentheses()
		return self

	def paren_length(self):
		# Returns the number of glyphs taken up by the expression's potential parentheses.
		# Usually 1 but can be larger for larger parentheses.
		if algebra_config['fast_paren_length'] == True:
			return 1
		yes_paren = self.copy().give_parentheses(True)
		no_paren = self.copy().give_parentheses(False)
		num_paren_glyphs = yes_paren.glyph_count - no_paren.glyph_count
		assert num_paren_glyphs > 0 and num_paren_glyphs % 2 == 0
		return num_paren_glyphs // 2

	@staticmethod
	def parenthesize_latex(str_func):
		# To decorate most subclasses' __str__ methods
		@wraps(str_func)
		def wrapper(expr, *args, **kwargs):
			pretex = str_func(expr, *args, **kwargs)
			if expr.parentheses:
				p1,p2 = expr.paren_symbols
				pretex = '\\left' + p1 + pretex + '\\right' + p2
			pretex = '{' + pretex + '}'
			return pretex
		return wrapper

	@staticmethod
	def parenthesize_glyph_count(gc_func):
		# To decorate most subclasses' get_glyph_count methods
		@wraps(gc_func)
		def wrapper(expr, *args, **kwargs):
			gc = gc_func(expr, *args, **kwargs)
			if isinstance(gc, int) and expr.parentheses:
				gc += 2 * expr.paren_length()
			return gc
		return wrapper

	@staticmethod
	def parenthesize_glyph_list(gl_func):
		# Shifts lists from get_glyphs_at_addigit by paren length when necessary
		@wraps(gl_func)
		def wrapper(expr, *args, **kwargs):
			gl = gl_func(expr, *args, **kwargs)
			shift = expr.parentheses * expr.paren_length()
			if shift:
				gl = [g + shift for g in gl]
			return gl
		return wrapper


	### Substitution ###

	def substitute_at_address(self, subex, address):
		subex = Smarten(subex)
		if len(address) == 0:
			return subex
		index = int(address[0])
		result = self.copy()
		new_child = result.children[index].substitute_at_address(subex, address[1:])
		result.children[index] = new_child
		Expression.__init__(result, *result.children)
		return result

	def substitute_at_addresses(self, subex, addresses):
		result = self.copy()
		for address in addresses:
			result = result.substitute_at_address(subex, address)
		return result

	def substitute(self, expression_dict):
		result = self.copy()
		dict_with_numbers = list(enumerate(expression_dict.items()))
		from .variables import Variable
		for i, (from_subex, to_subex) in dict_with_numbers:
			result = result.substitute_at_addresses(Variable(f'T_{i}'), result.get_addresses_of_subex(from_subex))
		for i, (from_subex, to_subex) in dict_with_numbers:
			result = result.substitute_at_addresses(to_subex, result.get_addresses_of_subex(Variable(f'T_{i}')))
		return result


	### Functions ###

	def is_function(self):
		from .functions.functions import Function
		return isinstance(self, Function) or any(child.is_function() for child in self.children)

	def __call__(self, *inputs):
		assert self.is_function(), 'Tried to function call an expression that cannot be interpreted as a function'
		from .functions.functions import ApplyFunction
		if len(inputs) == 1:
			arg = Smarten(inputs[0])
		elif len(inputs) > 1:
			from .combiners.sequences import Sequence
			arg = Sequence(*inputs)
		return ApplyFunction(self, arg)


	### Nesting ###
	# These do not work yet, regrettably
	def nest(self, direction='right', recurse=True):
		if len(self.children) <= 2:
			return self
		else:
			if direction == 'right':
				return type(self)(self.children[0], type(self)(*self.children[1:]).nest(direction, recurse))
			elif direction == 'left':
				return type(self)(type(self)(*self.children[:-1]).nest(direction, recurse), self.children[-1])
			else:
				raise ValueError(f"Invalid direction: {direction}. Must be right or left.")

	def denest(self, denest_all = False, match_type = None):
		if len(self.children) <= 1:
			return self
		if match_type is None:
			match_type = type(self)
		new_children = []
		for child in self.children:
			if type(child) == match_type:
				for grandchild in child.children:
					new_children.append(grandchild.denest(denest_all, match_type))
			elif denest_all:
				new_children.append(child.denest(True, match_type))
			else:
				new_children.append(child)
		return type(self)(*new_children)


	### Coloring ###

	def set_colors_by_glyph(self, glyph_color_dict):
		self._mob.set_colors_by_glyph(glyph_color_dict)
		return self

	def set_color(self, color, set_attribute=True):
		if set_attribute:
			self.color = color
		self.set_colors_by_glyph({g:color for g in range(len(self))})
		return self

	def set_color_by_children(self):
		addresses = self.get_all_addresses()
		while addresses:
			address = addresses.pop(0)
			subex = self.get_subex(address)
			if subex.color:
				glyphs_to_color = self.get_glyphs_at_address(address+'_')
				self.set_colors_by_glyph({g:subex.color for g in glyphs_to_color})
				addresses = [ad for ad in addresses if not ad.startswith(address)]

	def set_color_by_subex(self, subex_color_dict):
		for subex, color in subex_color_dict.items():
			for ad in self.get_addresses_of_subex(subex):
				self.get_subex(ad).color = color
				if self.get_subex(ad).parentheses and not subex.parentheses:
					ad += '_'
				glyphs_to_color = self.get_glyphs_at_address(ad)
				self.set_colors_by_glyph({g:subex.color for g in glyphs_to_color})
		return self

	def get_color_of_subex(self, subex): # This is awful lol
		for ad in self.get_addresses_of_subex(subex):
			subex = self.get_subex(ad)
			if hasattr(subex, 'color'):
				return subex.color		

	### Utilities ###

	def hash_key(self):
		return (self.__class__, tuple(self.children))

	def __repr__(self):
		max_length = 1e6
		string = type(self).__name__ + '(' + self.repr_string() + ')'
		if len(string) > max_length:
			string = string[:max_length-3] + '...'
		return string

	def repr_string(self):
		return self.__class__.__str__.__wrapped__(self) # Can be overriden in subclasses with an annoying latex string

	def is_negative(self):
		return False # catchall if not defined in subclasses

	def is_variable(self):
		from .variables import Variable
		return isinstance(self, Variable)

	def compute(self):
		# Define for operations, functions, etc
		raise NotImplementedError

	def evaluate(self):
		return Smarten(self.compute())

	def reciprocal(self):
		from .combiners.operations import Div
		if isinstance(self, Div):
			return Div(*self.children[::-1])
		else:
			return Div(1, self)

	def get_addressbook(self):
		all_addresses = self.get_all_addresses()
		for address in all_addresses.copy():
			if self.get_subex(address).parentheses:
				all_addresses.append(address + '_')
		return {
			address: self.get_glyphs_at_address(address)
			for address in all_addresses
		}

	def get_subexpression_chain(self, address):
		if address == '':
			return [self]
		else:
			return self.get_subexpression_chain(address[:-1]) + [self.get_subex(address)]

	def copy(self):
		_mob = self._mob
		self._mob = None
		copy = super().copy()
		self._mob = _mob
		copy._mob = _mob
		return copy


class Address(str):
	def __init__(self, *address_parts):
		if len(address_parts) == 1:
			arg = address_parts[0]
			if isinstance(arg, (str, list, tuple)):
				self.addigits = list(arg)
			elif isinstance(arg, int):
				self.addigits = [arg]
			elif isinstance(arg, Address):
				self.addigits = arg.addigits
			else:
				raise ValueError(f"Invalid address: {arg}")
		else:
			self.addigits = list(address_parts)

	def __getitem__(self, index):
		return self.addigits[index]

	def __len__(self):
		return len(self.addigits)

	def __repr__(self):
		return f'Address({self.addigits})'

	@classmethod
	def from_ints(cls, *ints):
		return cls(*[str(i) for i in ints])



class ExpressionContainer:
	# Nothing but a container so that you can make multiple expressions at a time.
	# Subclasses: Variables, Sets, Functions
	# a,b,c = Variables('abc')
	# mu,chi,psi = Variables('\\mu', '\\chi', '\\psi')
	# A,B,C = Sets('ABC')
	# Note that their glyph length will be assumed to be 1 unless otherwise passed.
	expression_type = Expression
	default_glyph_length = 1
	def __init__(self, *strings, glyph_length=None):
		if len(strings) == 1:
			strings = strings[0]
		self.glyph_length = glyph_length or self.default_glyph_length
		self.elements = self.generate_elements(*strings)
	
	def generate_elements(self, *strings):
		return [
			self.expression_type(
				symbol = s,
				symbol_glyph_length = self.glyph_length
			)
			for s in strings
		]
	
	def __iter__(self):
		return (exp for exp in self.elements)

