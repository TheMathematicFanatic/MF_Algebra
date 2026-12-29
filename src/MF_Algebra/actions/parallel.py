from ..expressions.expression_core import Expression
from .action_core import Action


class ParallelAction(Action):
	def __init__(self, *actions:Action, lag=0, **kwargs):
		self.actions = list(actions)
		self.lag = lag
		for act in self.actions:
			act.get_addressmap_decorators = (Action.preaddress_get_addressmap,)
			# The parent will handle the parens and op changes because they could be "between" the children
		super().__init__(**kwargs)
	
	def accept_input(self, input_expression: Expression):
		for act in self.actions:
			act.accept_input(input_expression)
		return super().accept_input(input_expression)
	
	def reset_caches(self, **kwargs):
		for act in self.actions:
			act.reset_caches(**kwargs)
		return super().reset_caches(**kwargs)
	
	def get_output_expression(self, input_expression:Expression):
		expr = input_expression
		for action in self.actions:
			expr = action.get_output_expression(expr)
		return expr
	
	def get_addressmap(self, input_expression:Expression, output_expression:Expression):
		total_addressmap = []
		for i,act in enumerate(self.actions):
			for entry in act.addressmap:
				if len(entry) == 2: entry.append({})
				entry[2]['delay'] = entry[2].get('delay', 0) + i*self.lag
				total_addressmap.append(entry)
		return total_addressmap

	def create_parallel(self, other):
		if isinstance(other, Action):
			return ParallelAction(*self.actions, other)
		elif isinstance(other, ParallelAction):
			return ParallelAction(*self.actions, *other.actions)
		else:
			return NotImplemented

	def hash_key(self):
		return hash((self.__class__,) + tuple(self.actions))

