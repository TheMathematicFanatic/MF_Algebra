from .action_core import Action, IncompatibleExpression
from typing import Literal
from ..expressions import Expression

class Permutation:
	def __init__(self, *order):
		# Permutation(1,0,3,2)
		self.order = order

	def __len__(self):
		return len(self.order)

	def __call__(self, n):
		assert isinstance(n, int) and n >= 0
		if 0 <= n < len(self.order):
			return self.order[n]
		else:
			return n

	def __matmul__(self, other):
		assert isinstance(other, Permutation)
		N = max(len(self), len(other))
		return Permutation(*[self(other(n)) for n in range(N)])

	def inverse_call(self, n):
		if n in self.order:
			return self.order.index(n)
		else:
			return n

	def __invert__(self):
		return Permutation(*[self.inverse_call(n) for n in range(len(self))])

	@classmethod
	def from_cycles(cls, *cycles):
		order = []
		all_values_present = {n for cycle in cycles for n in cycle}
		max_val = max(all_values_present)
		for i in range(max_val+1):
			if i in all_values_present:
				for cycle in cycles:
					if i in cycle:
						index = cycle.index(i)
						index += 1
						value = cycle[index % len(cycle)]
						order.append(value)
						break
			else:
				order.append(i)
			i += 1
		return cls(*order)

	def __repr__(self):
		return 'Permutation' + str(self.order)



class permute_children_(Action):
	def __init__(
		self,
		permutation: Permutation,
		mode: Literal['arc', 'straight'] = 'arc',
		arc_size: float = 2.5,
		**kwargs
	):
		self.permutation = permutation
		self.mode = mode
		self.arc_size = arc_size
		super().__init__(**kwargs)

	def get_output_expression(self, input_expression: Expression | None = None):
		original_children = input_expression.children.copy()
		input_expression.children = [
			original_children[self.permutation(i)]
			for i in range(len(input_expression.children))
		]
		return input_expression

	def get_addressmap(self, input_expression: Expression | None = None):
		assert len(input_expression.children) >= len(self.permutation)
		
		if self.mode == 'arc':
			kwarg_dict = {'path_arc': self.arc_size}
		elif self.mode == 'straight':
			kwarg_dict == {}
		else:
			raise ValueError(f"Invalid mode: {self.mode}. Must be 'arc' or 'straight'.")
		
		addressmap = [
			[str(self.permutation(n)), str(n), kwarg_dict]
			for n in range(len(self.permutation))
		]

		from ..expressions.combiners import Combiner
		if isinstance(input_expression, Combiner):
			addressmap.append(['+', '+', kwarg_dict])

		return addressmap


# class swap_children_(permute_children_):
# 	def __init__(self, **kwargs):
# 		super().__init__(
# 			permutation = Permutation(1,0),
# 			**kwargs
# 		)


class swap_children_(Action):
	def __init__(self, arc_size = 3, **kwargs):
		self.arc_size = arc_size
		super().__init__(**kwargs)
	
	def get_output_expression(self, input_expression):
		if len(input_expression.children) != 2:
			raise IncompatibleExpression(f'Cannot swap other than 2 children')
		left,right = input_expression.children
		exp_type = type(input_expression)
		return exp_type(right, left)

	def get_addressmap(self, input_expression):
		return [
			['0', '1', {'path_arc':self.arc_size}],
			['1', '0', {'path_arc':self.arc_size}],
		]
	
	def get_trigger_addresses(self, input_expression):
		return [self.preaddress + '+']

swap = swap_children_()


class commute_(swap_children_):
	def get_output_expression(self, input_expression):
		from ..expressions.combiners import Add, Mul, Equation #TODO
		from ..logic.operations import And, Or, Xor, Iff
		if isinstance(input_expression, (Add, Mul, Equation, And, Or, Xor, Iff)):
			if len(input_expression.children) != 2:
				raise IncompatibleExpression(f'Cannot swap other than 2 children')
			left,right = input_expression.children
			exp_type = type(input_expression)
			return exp_type(right, left)
		else:
			raise IncompatibleExpression