from .algebra_core import AlgebraicAction
from ..expressions import a, b, n, x, y, Rad, Log


class SimplificationRule(AlgebraicAction):
	pass
		


# Identities

class add_zero_R_(SimplificationRule):
	template1 = a + 0
	template2 = a
	template_addressmap = [['+1', []]]

class add_zero_L_(SimplificationRule):
	template1 = 0 + a
	template2 = a
	template_addressmap = [['+0', []]]

class sub_zero_R_(SimplificationRule):
	template1 = a - 0
	template2 = a
	template_addressmap = [['-1', []]]

class sub_zero_L_(SimplificationRule):
	template1 = 0 - a
	template2 = -a
	template_addressmap = [['0', []], ['-', '-']]

class sub_same_(SimplificationRule):
	template1 = a - a
	template2 = 0
	template_addressmap = [['', '']]

class mul_zero_R_(SimplificationRule):
	template1 = a * 0
	template2 = 0
	template_addressmap = [['*0', []]]

class mul_zero_L_(SimplificationRule):
	template1 = 0 * a
	template2 = 0
	template_addressmap = [['*1', []]]

class mul_one_L_(SimplificationRule):
	template1 = 1 * a
	template2 = a
	template_addressmap = [['*0', []]]

class mul_one_R_(SimplificationRule):
	template1 = a * 1
	template2 = a
	template_addressmap = [['*1', []]]

class div_one_R_(SimplificationRule):
	template1 = a / 1
	template2 = a
	template_addressmap = [['/1', []]]

class div_zero_L_(SimplificationRule):
	template1 = 0 / a
	template2 = 0
	template_addressmap = [['/1', []]]

class div_same_(SimplificationRule):
	template1 = a / a
	template2 = 1
	template_addressmap = [['', '']]

class pow_one_R_(SimplificationRule):
	template1 = a ** 1
	template2 = a
	template_addressmap = [['^1', []]]

class pow_one_L_(SimplificationRule):
	template1 = 1 ** a
	template2 = 1
	template_addressmap = [['^1', []]]

class pow_zero_R_(SimplificationRule):
	template1 = a ** 0
	template2 = 1
	template_addressmap = [['', '']]

class pow_zero_L_(SimplificationRule):
	template1 = 0 ** a
	template2 = 0
	template_addressmap = [['^1', []]]



# Inverses

class add_sub_(SimplificationRule):
	template1 = a + b - b
	template2 = a
	template_addressmap = [['-0+', []]]

class sub_add_(SimplificationRule):
	template1 = a - b + b
	template2 = a
	template_addressmap = [['+0-', []]]

class mul_div_R_(SimplificationRule):
	template1 = (a * b) / b
	template2 = a
	template_addressmap = [['/0*', []]]

class mul_div_L_(SimplificationRule):
	template1 = (b * a) / b
	template2 = a
	template_addressmap = [['/0*', []]]

class div_mul_R_(SimplificationRule):
	template1 = (a / b) * b
	template2 = a
	template_addressmap = [['*0/', []]]

class div_mul_L_(SimplificationRule):
	template1 = b * (a / b)
	template2 = a
	template_addressmap = [['*1/', []]]

class pow_root_(SimplificationRule):
	template1 = Rad(b)(a**b)
	template2 = a
	template_addressmap = [['0f', []]]

class root_pow_(SimplificationRule):
	template1 = Rad(b)(a) ** b
	template2 = a
	template_addressmap = [['00f', []]]

class exp_log_(SimplificationRule):
	template1 = Log(b)(b**a)
	template2 = a
	template_addressmap = [['0f', []]]

class log_exp_(SimplificationRule):
	template1 = b ** Log(b)(a)
	template2 = a
	template_addressmap = [['10f', []]]



# Distribution
# I'd really like to generalize all these to a single action class for all
# compatible operation types and any number of children, but I haven't been
# able to figure that out yet and I have practical need now.

class dist_mul_add_L_(SimplificationRule):
	template1 = a*(x+y)
	template2 = a*x+a*y
	template_addressmap = [['*', []], [[], '0*'], [[], '1*']]
	var_kwarg_dict = {a:{'path_arc':-3}}
	trigger_vars = [a]
	label = 'distribute'

class dist_mul_add_R_(SimplificationRule):
	template1 = (x+y)*a
	template2 = x*a+y*a
	template_addressmap = [['*', []], [[], '0*'], [[], '1*']]
	var_kwarg_dict = {a:{'path_arc':3}}
	trigger_vars = [a]
	label = 'distribute'

class dist_mul_sub_L_(SimplificationRule):
	template1 = a*(x-y)
	template2 = a*x-a*y
	template_addressmap = [['*', []], [[], '0*'], [[], '1*']]
	var_kwarg_dict = {a:{'path_arc':-3}}
	trigger_vars = [a]
	label = 'distribute'

class dist_mul_sub_R_(SimplificationRule):
	template1 = (x-y)*a
	template2 = x*a-y*a
	template_addressmap = [['*', []], [[], '0*'], [[], '1*']]
	var_kwarg_dict = {a:{'path_arc':3}}
	trigger_vars = [a]
	label = 'distribute'

class dist_neg_add_(SimplificationRule):
	template1 = -(x+y)
	template2 = -x-y
	template_addressmap = [['-', '0-'], ['-', '-', {'path_arc':-2}]]

class dist_neg_sub_(SimplificationRule):
	template1 = -(x-y)
	template2 = -x+y
	template_addressmap = [['-', '0-'], ['-', '+', {'path_arc':-2}], ['0-', '+']]

class dist_div_add_(SimplificationRule):
	template1 = (x+y)/a
	template2 = x/a+y/a
	template_addressmap = [['/', '0/', {'run_time':0.8}], ['/', '1/', {'run_time':0.8}]]
	trigger_vars = [a]

class dist_div_sub_(SimplificationRule):
	template1 = (x-y)/a
	template2 = x/a-y/a
	template_addressmap = [['/', '0/', {'run_time':0.8}], ['/', '1/', {'run_time':0.8}]]
	trigger_vars = [a]

class dist_pow_mul_(SimplificationRule):
	template1 = (x*y)**a
	template2 = x**a * y**a
	template_addressmap = [['0*', '*']]
	trigger_vars = [a]

class dist_pow_div_(SimplificationRule):
	template1 = (x/y)**a
	template2 = x**a / y**a
	template_addressmap = [['0/', '/']]
	trigger_vars = [a]



# Exponent Properties

class pow_mul_(SimplificationRule):
	template1 = x**a * x**b
	template2 = x**(a+b)
	template_addressmap = [['*', '1+']]
	var_kwarg_dict = {x:{'path_arc':2}}

class pow_div_(SimplificationRule):
	template1 = x**a / x**b
	template2 = x**(a-b)
	template_addressmap = [['/', '1-']]
	var_kwarg_dict = {x:{'path_arc':-2}}

class pow_pow_(SimplificationRule):
	template1 = (x**a)**b
	template2 = x**(a*b)
	template_addressmap = []

class neg_neg_(SimplificationRule):
	template1 = -(-a)
	template2 = a
	template_addressmap = [['-0-', []]]

class neg_pow_A_(SimplificationRule):
	template1 = x**-n
	template2 = 1/x**n
	template_addressmap = [['1-', '/'], [[], '0']] # Stylish!

class neg_pow_B_(SimplificationRule):
	template1 = (a/b)**-n
	template2 = (b/a)**n
	template_addressmap = [['1-', []]]



# Radical Properties

class root_to_power_A_(SimplificationRule):
	template1 = Rad(n)(x)
	template2 = x**(1/n)
	template_addressmap = [['0f','1/'], [[], '10', {'delay':0.5}]]

class root_to_power_B_(SimplificationRule):
	template1 = Rad(b)(x**a)
	template2 = x**(a/b)
	template_addressmap = [['0f', '1/']]

class root_mul_(SimplificationRule):
	template1 = Rad(n)(a*b)
	template2 = Rad(n)(a) * Rad(n)(b)
	template_addressmap = [['1*','*'], ['0f','00f'], ['0f','10f']]

class root_div_(SimplificationRule):
	template1 = Rad(n)(a/b)
	template2 = Rad(n)(a) / Rad(n)(b)
	template_addressmap = [['1/','/'], ['0f','00f'], ['0f','10f']]



# Log Properties

class log_mul_(SimplificationRule):
	template1 = Log(b)(x*y)
	template2 = Log(b)(x) + Log(b)(y)
	template_addressmap = [['1*','+'], ['0f','00f'], ['0f','10f']]

class log_div_(SimplificationRule):
	template1 = Log(b)(x/y)
	template2 = Log(b)(x) - Log(b)(y)
	template_addressmap = [['1*','+'], ['0f','00f'], ['0f','10f']]

class log_pow_(SimplificationRule):
	template1 = Log(b)(x**a)
	template2 = a*Log(b)(x)
	template_addressmap = [['1^','*'], ['0f','10f']]
	var_kwarg_dict = {a:{'path_arc':3}}

# class log_change_base_(SimplificationRule):
# 	template1 = Log(a)(x)
# 	template2 = Log(b)(x) / Log(b)(a)
# 	template_addressmap = [['0f','00f'], ['0f','10f'], [[],'/']]






