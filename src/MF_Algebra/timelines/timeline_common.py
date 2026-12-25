from .timeline_core import Timeline
from .timeline_variants import AutoTimeline, CombinedRuleTimeline
from ..expressions import Expression, Relation
from ..actions import evaluate_, swap_children_, IncompatibleExpression
from typing import Literal, Type


class Evaluate(AutoTimeline):
	first_expression = None
	mode = 'one at a time'
	allowed_type = None
	color_mode = None
	def __init__(self,
		first_expression: Expression | None = None,
		mode: Literal['one at a time', 'all at once'] = None,
		allowed_type: Type[Expression] | None = None,
		color_mode: Literal[None, 'combine'] = None,
		**kwargs
	):
		self.first_expression = self.first_expression or first_expression
		self.mode = mode or self.mode
		self.allowed_type = self.allowed_type or allowed_type
		self.color_mode = self.color_mode or color_mode
		super().__init__(**kwargs)
		if self.first_expression is not None:
			self.add_expression_to_start(self.first_expression)

	def decide_next_action(self, index: int, mode=None):
		if mode is None:
			mode = self.mode
		if mode == 'one at a time':
			last_exp = self.get_expression(index)
			twig_ads = last_exp.get_all_twig_addresses()
			for twig_ad in twig_ads:
				if not isinstance(last_exp.get_subex(twig_ad), Relation):
					try:
						action = evaluate_(allowed_type=self.allowed_type, color_mode=self.color_mode).pread(twig_ad)
						action.get_output_expression(last_exp)
						return action
					except (ValueError, IncompatibleExpression):
						pass
			return None
		elif mode == 'all at once':
			last_exp = self.get_expression(index)
			twig_ads = last_exp.get_all_twig_addresses()
			acceptable_twig_ads = []
			for twig_ad in twig_ads:
				try:
					action = evaluate_(allowed_type=self.allowed_type, color_mode=self.color_mode).pread(twig_ad)
					action.get_output_expression(last_exp)
					acceptable_twig_ads.append(twig_ad)
				except (ValueError, IncompatibleExpression):
					pass
			if len(acceptable_twig_ads) == 0:
				return None
			return evaluate_(allowed_type=self.allowed_type).pread(*acceptable_twig_ads)
		else:
			raise ValueError(f'Invalid mode: {mode}')



class Solve(AutoTimeline):
	def __init__(self,
		solve_for: Expression | None = None,
		first_expression: Expression | None = None,
		final_preferred_side: Literal['left', 'right'] = 'left',
		always_preferred_side: Literal['left', 'right', None] = None,
		auto_evaluate: bool = True,
		**kwargs
	):
		super().__init__(**kwargs)
		self.solve_for = solve_for
		self.auto_evaluate = auto_evaluate
		self.all_actions_to_try = []
		self.final_preferred_side = final_preferred_side
		self.always_preferred_side = always_preferred_side
		from ..algebra.equations import EquationManeuver
		for maneuver_ in EquationManeuver.__subclasses__():
			self.all_actions_to_try += [
				maneuver_(),
				maneuver_().reverse(),
				maneuver_().flip(),
				maneuver_().reverse_flip()
			]
		if first_expression is not None:
			self.add_expression_to_start(first_expression)

	def decide_next_action(self, index:int):
		last_exp = self.get_expression(index)
		if self.solve_for is None:
			self.solve_for = last_exp.get_all_variables().pop()
		current_addresses = last_exp.get_addresses_of_subex(self.solve_for)
		if len(current_addresses) != 1:
			print(f"Solve: I don't know what to do if variable appears {len(current_addresses)} times")
			return None
		current_address = current_addresses[0]

		if self.always_preferred_side:
			if current_address[0] == '0' and self.always_preferred_side == 'right':
				return swap_children_()
			if current_address[0] == '1' and self.always_preferred_side == 'left':
				return swap_children_()

		if self.auto_evaluate:
			try:
				result = (Evaluate(last_exp)).decide_next_action(0)
				if result is not None:
					return result
			except IncompatibleExpression:
				pass
		if len(current_address) == 1:
			self._solved = True
			if current_address == '1' and self.final_preferred_side == 'left':
				return swap_children_()
			elif current_address == '0' and self.final_preferred_side == 'right':
				return swap_children_()
			else:
				return None

		if self.solve_for is not None:
			successful_outputs = []
			for maneuver in self.all_actions_to_try:
				try:
					next_exp = maneuver.get_output_expression(last_exp)
					new_address = next_exp.get_addresses_of_subex(self.solve_for)[0]
					successful_outputs.append((maneuver, new_address))
				except IncompatibleExpression:
					pass
			
			if len(successful_outputs) == 0:
				return None
			shortest_result = min(successful_outputs, key=lambda p: len(p[1]))
			assert len(shortest_result[1]) <= len(current_address)
			return shortest_result[0]

		return None

	def set_solve_for(self, var):
		self.solve_for = var
		self.resume()
		return self
	
	@property
	def solution(self):
		last_exp = self.expressions[-1]
		solve_for_ad = last_exp.get_addresses_of_subex(self.solve_for)[0]
		if self._solved and len(solve_for_ad) == 1:
			return last_exp.get_subex(str(1-int(solve_for_ad)))
		else:
			return None
			

class EvaluateAndSolve(CombinedRuleTimeline):
	def __init__(self, *args, **kwargs):
		super().__init__(Evaluate, Solve, *args, **kwargs)


class SolveAndEvaluate(Solve, Evaluate):
	def __init__(self, *args, **kwargs):
		Solve.__init__(self, *args, **kwargs)
		Evaluate.__init__(self, *args, **kwargs)
	
	def decide_next_action(self, index):
		return super().decide_next_action(index)


# Frankly all Timelines need to be rearchitected
# This shitty way of doing things is temporary (lol)
# Just adding this so I can finally turn on the button in Symplay

class Simplify(AutoTimeline):
	def __init__(self,
		auto_evaluate:bool = True,
		**kwargs
	):
		super().__init__(**kwargs)
		self.auto_evaluate = auto_evaluate
		self.all_actions_to_try = []
		from ..algebra.simplify import SimplificationRule
		for rule_ in SimplificationRule.__subclasses__():
			self.all_actions_to_try += [
				rule_()
			]

	def decide_next_action(self, index:int):
		last_exp = self.get_expression(index)

		for rule in self.all_actions_to_try:
			addresses_to_try = last_exp.get_all_addresses_of_type(type(rule.template1))
			for ad in addresses_to_try:
				try:
					last_exp >= rule.pread(ad)
					return rule.pread(ad)
				except IncompatibleExpression:
					pass

		if self.auto_evaluate:
			try:
				result = (Evaluate(last_exp)).decide_next_action(0) #bruh
				if result is not None:
					return result
			except IncompatibleExpression:
				pass

		return None

# This is horrible -_-