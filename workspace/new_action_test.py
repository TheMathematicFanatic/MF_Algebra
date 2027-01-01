from MF_Algebra import *

swap_children_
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



class Rearrange(Action):
	def pre_process_expression(self, input_expression:Expression):
		exp = input_expression.copy()
		assert isinstance(exp, Sub)
		a = exp.children[0].children[0]
		b = exp.children[1]
		return SilentAdd(-a, -b)

	def get_output_expression(self, input_expression:Expression):
		exp = input_expression.copy()
		exp.children.reverse()
		return exp
	
	def post_process_expression(self, output_expression:Expression):
		exp = output_expression.copy()
		a = exp.children[0].children[0]
		b = exp.children[1].children[0]
		return Sub(-a, b)


	def get_addressmap(self, input_expression:Expression, output_expression:Expression):
		return [
			['0', '1', {'path_arc':2}],
			['1', '0', {'path_arc':2}],
		]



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

		A = 100/(five+13)
		sr.accept_input(A)
		# self.add(A.mob)
		# self.play(e.get_animation())
		self.embed()




# e = evaluate_().right()
# A = five*(three+eight)
# e.accept_input(A)
# out = e.output_expression
# admap = e.get_addressmap(A, out)
# admap2 = e.addressmap
# glyphmap = e.glyphmap
# # e.get_animation()
# None


class TestNewActions2(Scene):
	def construct(self):
		re = Rearrange()
		A = -x - 5*y
		# re = Rearrange().pread('1')
		# A = 1/(-x-5*y)
		re.accept_input(A)
		self.embed()
		

# re = Rearrange()
# A = -x - 5*y
# re = Rearrange().pread('1')
# A = 1/(-x-5*y)
# re.accept_input(A)
# re.glyphmap

def debug():
	A = x**2+y**2
	B = A/A + A/A
	C = B**B + B**B

	swap = swap_children_().pread('1001')

	swap.accept_input(C)
	None
	swap.input_expression
	None
	swap.output_expression
	None
	swap.addressmap
	None
	swap.glyphmap
	None

debug()
