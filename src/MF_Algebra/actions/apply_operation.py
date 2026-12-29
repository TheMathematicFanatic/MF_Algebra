from .action_core import Action
from ..expressions.expression_core import Expression
from ..expressions.combiners.operations import BinaryOperation, Add, Sub, Mul, Div, Pow, UnaryOperation, Negative
from ..expressions.combiners.relations import Equation
from ..expressions.functions.functions import ApplyFunction
from ..utils import Smarten
from ..api import Write
from typing import Literal, Type


class apply_binary_operation_(Action):
	OpClass = None
	side = 'right'
	introducer = Write

	def __init__(self,
		other: Expression,
		side: Literal['left', 'right'] | None = None,
		OpClass: Type[BinaryOperation] | None = None,
		introducer = None,
		**kwargs
		):
		self.other = Smarten(other)
		self.side = side or self.side
		self.OpClass = OpClass or self.OpClass
		self.introducer = introducer or self.introducer
		super().__init__(**kwargs)

	def get_output_expression(self, input_expression):
		if self.side == 'right':
			output_expression = self.OpClass(input_expression, self.other)
		elif self.side == 'left':
			output_expression = self.OpClass(self.other, input_expression)
		else:
			raise ValueError(f'Invalid side: {self.side}. Must be left or right.')
		return output_expression

	def get_addressmap(self, input_expression, output_expression):
		if self.side == 'right':
			return [
				['', '0'],
				[[], '+', {'delay':0.5}],
				[[], '1', {'delay':0.6}]
			]
		elif self.side == 'left':
			return [
				['', '1'],
				[[], '0', {'delay':0.5}],
				[[], '+', {'delay':0.6}]
			]
		else:
			raise ValueError(f'Invalid side: {self.side}. Must be left or right.')

	def __repr__(self):
		return type(self).__name__ + '(' + str(self.other) + ')'


class add_(apply_binary_operation_):
	OpClass = Add

class sub_(apply_binary_operation_):
	OpClass = Sub

class mul_(apply_binary_operation_):
	OpClass = Mul

class div_(apply_binary_operation_):
	OpClass = Div

class pow_(apply_binary_operation_):
	OpClass = Pow

class equals_(apply_binary_operation_):
	OpClass = Equation

class apply_func_(apply_binary_operation_):
	OpClass = ApplyFunction
	side = 'left'


class apply_unary_operation_(Action):
	OpClass = None
	introducer = Write

	def __init__(self,
		OpClass = None,
		introducer = None, # Manim introducer animation
		**kwargs):
		self.OpClass = OpClass or self.OpClass
		self.introducer = introducer or self.introducer
		super().__init__(**kwargs)

	def get_output_expression(self, input_expression:Expression):
		return self.OpClass(input_expression)

	def get_addressmap(self, input_expression:Expression, output_expression:Expression):
		return [
			['', '0'],
			[[], '+', {'delay':0.5}],
		]


class negate_(apply_unary_operation_):
	OpClass = Negative
	introducer = Write
