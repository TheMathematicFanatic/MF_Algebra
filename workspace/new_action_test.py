from MF_Algebra import *


class swap_children_(Action):
	def get_output_expression(self, input_expression):
		exp = input_expression.copy()
		exp.children.reverse()
		return exp
	
	def get_addressmap(self, input_expression, output_expression):
		return [
			['0', '1', {'path_arc': 2}],
			['1', '0', {'path_arc': 2}]
		]


class evaluate_(Action):
	def get_output_expression(self, input_expression):
		return input_expression.evaluate()
	
	def get_addressmap(self, input_expression, output_expression):
		return [['', '']]


class div_(Action):
	def __init__(self, val, **kwargs):
		self.val = Smarten(val)
		super().__init__(self, **kwargs)
	
	def get_output_expression(self, input_expression):
		return input_expression / self.val
	
	def get_addressmap(self, input_expression, output_expression):
		return [
			['', '0'],
			[Write, '/1']
		]


class pow_(Action):
	def __init__(self, val, **kwargs):
		self.val = Smarten(val)
		super().__init__(self, **kwargs)
	
	def get_output_expression(self, input_expression):
		return input_expression ** self.val
	
	def get_addressmap(self, input_expression, output_expression):
		return [
			['', '0'],
			[[], '^1']
		]

class substitute_(Action):
	def __init__(self, sub_dict = {}, **kwargs):
		self.sub_dict = sub_dict
		super().__init__(self, **kwargs)

	def get_output_expression(self, input_expression:Expression):
		return input_expression.substitute(self.sub_dict)

	def get_addressmap(self, input_expression:Expression, output_expression:Expression):
		target_addresses = []
		for target in self.sub_dict.keys():
			target_addresses += input_expression.get_addresses_of_subex(target)
		return [[ad, ad] for ad in target_addresses]



class NewTimeline(MF_Base):
	def __init__(self):
		self.steps = []




class TestNewActions(Scene):
	def construct(self):
		s = swap_children_()
		sl = swap_children_().left()
		sr = swap_children_().right()
		sb = swap_children_().both() # doesn't work because Parallel isn't updated
		d = div_(8)
		e = evaluate_()

		sub = substitute_({15:x})

		p = pow_(3)

		A = three/six+eight/16
		e.accept_input(A)
		out = e.output_expression
		admap = e.get_addressmap(A, out)

		self.add(A.mob)
		self.play(e.get_animation())
		self.embed()




e = evaluate_().right()
A = five*(three+eight)
e.accept_input(A)
out = e.output_expression
admap = e.get_addressmap(A, out)
admap2 = e.addressmap
glyphmap = e.glyphmap
# e.get_animation()
None
