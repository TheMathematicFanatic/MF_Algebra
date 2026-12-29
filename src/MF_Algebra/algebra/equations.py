from .algebra_core import AlgebraicAction
from ..actions.permutations import swap_children_
from ..expressions.variables import a,b,c
from ..expressions.functions.radicals import Rad, sqrt
from ..expressions.functions.logarithms import Log, ln
from ..expressions.numbers.real import e
from ..expressions.combiners.operations import PositiveNegative, Div
from copy import deepcopy


class EquationManeuver(AlgebraicAction):
	# Watch out, I don't think these cannot be preaddressed currently.
	# But I can't conceive of why you'd want to do that anyway.
	# Perhaps for a sequence of equations?
	label = 'move to other side'

	def reverse(self):
		self = self.copy()
		# swaps input and output templates
		self.template1, self.template2 = self.template2, self.template1
		# modifies addressmap accordingly
		# (swap order and negate path_arcs)
		admap_copy = deepcopy(self.template_addressmap)
		for entry in admap_copy:
			entry[0], entry[1] = entry[1], entry[0]
			if len(entry) == 3 and 'path_arc' in entry[2].keys():
				entry[2]['path_arc'] = -entry[2]['path_arc']
		self.template_addressmap = admap_copy

		return self

	def flip(self):
		self = self.copy()
		# flips the equations of both templates
		swap = swap_children_()
		self.template1 ^= swap
		self.template2 ^= swap
		# modifies addressmap accordingly
		# (swap first character of addresses and negate path_arcs)
		admap_copy = deepcopy(self.template_addressmap)
		for entry in admap_copy:
			if isinstance(entry[0], str):
				entry[0] = str(1-int(entry[0][0])) + entry[0][1:]
			if isinstance(entry[1], str):
				entry[1] = str(1-int(entry[1][0])) + entry[1][1:]
			if len(entry) == 3 and 'path_arc' in entry[2].keys():
				entry[2]['path_arc'] = -entry[2]['path_arc']
		self.template_addressmap = admap_copy

		return self

	def reverse_flip(self):
		return self.reverse().flip()
	
	@classmethod
	def all_actions(cls):
		actions = []
		for maneuver_ in cls.__subclasses__():
			actions += [
				maneuver_(),
				maneuver_().reverse(),
				maneuver_().flip(),
				maneuver_().reverse_flip()
			]
		return actions


class alg_add_R(EquationManeuver):
	template1 = a + b | c
	template2 = a | c - b
	trigger_vars = [b]
	template_addressmap = (
		['01', '11', {'path_arc':3}],
		['0+', '1-', {'path_arc':3}],
	)


class alg_add_L(EquationManeuver):
	template1 = a + b | c
	template2 = b | c - a
	trigger_vars = [a]
	template_addressmap = (
		['00', '11', {'path_arc':3}],
		['0+', '1-', {'path_arc':3}]
	)


class alg_mul_R(EquationManeuver):
	template1 =	a * b | c
	template2 = a | c / b
	trigger_vars = [b]
	template_addressmap = (
		['01', '11', {'path_arc':3}],
		['0*', [], {'run_time':0.5}],
		[[], '1/', {'run_time':0.5, 'delay':0.5}]
	)
	
	def reverse(self):
		self = super().reverse()
		self.template_addressmap = (
			['11', '01', {'path_arc':-3}],
			[[], '0*', {'run_time':0.5, 'delay':0.5}],
			['1/', [], {'run_time':0.5}]
		)
		return self


class alg_mul_L(EquationManeuver):
	template1 = a * b | c
	template2 = b | c / a
	trigger_vars = [a]
	template_addressmap = (
		['00', '11', {'path_arc':3}],
		['0*', [], {'run_time':0.5}],
		[[], '1/', {'run_time':0.5, 'delay':0.5}]
	)

	def reverse(self):
		self = super().reverse()
		self.template_addressmap = (
			['11', '00', {'path_arc':-3}],
			[[], '0*', {'run_time':0.5, 'delay':0.5}],
			['1/', [], {'run_time':0.5}]
		)
		return self


class alg_pow_2_R(EquationManeuver):
	template1 = a**2 | b
	template2 = a | PositiveNegative(sqrt(b))
	trigger_vars = [2]
	template_addressmap = (
		['01', '100f', {'path_arc':-1}],
		[[], '1~', {'delay':0.75, 'run_time':0.75}]
	)
	
	def reverse(self): # Hopefully this never happens lol
		self = super().reverse()
		self.template_addressmap = (
			['10f', '01', {'path_arc':1}],
		)
		return self


class alg_pow_R(EquationManeuver):
	template1 = a**b | c
	template2 = a | Rad(b)(c)
	trigger_vars = [b]
	template_addressmap = (
		['01', '100', {'path_arc':-1}],
		[[], '10f', {'delay':0.25, 'run_time':0.75}],
	)
	
	def reverse(self):
		self = super().reverse()
		self.template_addressmap = (
			['100', '01', {'path_arc':1}],
			['10f', [], {'run_time':0.5}]
		)
		return self


class alg_pow_e_L(EquationManeuver):
	template1 = e**a | b
	template2 = a | ln(b)
	trigger_vars = [e]
	template_addressmap = (
		['00', '10f', {'path_arc':1.5}],
	)
	
	def reverse(self):
		self = super().reverse()
		self.template_addressmap = (
			['10f', '00', {'path_arc':-1.5}],
		)
		return self


class alg_pow_L(EquationManeuver):
	template1 = a**b | c
	template2 = b | Log(a)(c)
	trigger_vars = [a]
	template_addressmap = (
		['00', '100', {'path_arc':1.5}],
		[[], '10f', {'delay':0.75, 'run_time':0.75}],
	)
	
	def reverse(self):
		self = super().reverse()
		self.template_addressmap = (
			['100', '00', {'path_arc':-1.5}],
			['10f', [], {'run_time':0.5}]
		)
		return self


# class alg_neg_R(EquationManeuver):
# 	template1 = -a | b
# 	template2 = a | -b
# 	trigger_addresses = ['0-']
# 	template_addressmap = (
# 		['0-', '1-', {'path_arc':3}],
# 	)
# 	var_condition_dict = {b: lambda exp: not exp.is_negative()}


# class alg_neg_both(EquationManeuver):
# 	template1 = -a | -b
# 	template2 = a | b
# 	trigger_addresses = ['0-', '1-']
# 	template_addressmap = (
# 		['0-', []],
# 		['1-', []],
# 	)
# 	var_condition_dict = {
# 		a: lambda exp: not exp.is_negative(),
# 		b: lambda exp: not exp.is_negative()
# 	}



# class alg_swap_sub_L(EquationManeuver):
# 	template1 = a - b | c
# 	template2 = b - a | -c
# 	var_condition_dict = {c: lambda c: not c.is_negative()}
# 	var_kwarg_dict = {a:{'path_arc':3}, b:{'path_arc':3}}
# 	trigger_addresses = ['0-']


# class alg_sub_L(EquationManeuver):
# 	template1 = a - b | c
# 	template2 = -b | c - a
# 	trigger_vars = [a]
# 	template_addressmap = (
# 		['00', '11', {'path_arc':3}],
# 		['0-', '0-'],
# 		[[], '1-'],
# 	)
# 	var_condition_dict = {b: lambda exp: not exp.is_negative()}


# class alg_div_L(EquationManeuver):
# 	template1 = a / b | c
# 	template2 = 1 / b | c / a
# 	trigger_vars = [a]
# 	template_addressmap = (
# 		['00', '11', {'path_arc':4}],
# 		['0/', '0/'],
# 		[[], '00'],
# 		[[], '1/'],
# 	)
# 	var_condition_dict = {
# 		b: lambda exp: not isinstance(exp, Div),
# 		a: lambda exp: not exp == 1
# 	}


