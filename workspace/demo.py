from MF_Tools.dual_compatibility import *
from MF_Algebra import *


class DemoScene(Scene):
	def construct(self):
		self.construct_then_fade()
		self.wait()
		self.play(*[FadeOut(mob) for mob in self.mobjects])

	def construct_then_fade():
		pass



class Demo_Evaluate(DemoScene):
	def construct_then_fade(self):
		algebra_config['multiplication_mode'] = 'dot'
		x.color = RED
		y.color = BLUE
		exp = f(x,y) | 3*x**2-(4+x)/sqrt(y-1)
		T = (exp
			>> substitute_({x:8, y:10}, maintain_color=True)
			>> Evaluate()
		)
		T.get_vgroup().scale(0.75)
		T.play_all(self, wait_between=0.5)










class Demo_Solve(DemoScene):
	def construct_then_fade(self):
		eq = 13/(x+8)**2+5 | 10
		T = Solve(x, eq)
		T.play_all(self)
		self.embed()



class Demo_Solve_2(DemoScene):
	def construct_then_fade(self):
		algebra_config['always_color'] = {x:RED, y:BLUE, z:GREEN}
		algebra_config['autoparenmap_mode'] = 'stupid'
		eq = a*x + b*5**y | c*z
		T = eq >> Solve(y)
		T.play_all(self)




class Demo_Solve_3(DemoScene):
	def construct_then_fade(self):
		v.color = GREEN
		eq = 3*v+8 | 32
		T = eq >> Solve(v)
		T.play_all(self, wait_between=1)
		self.embed()


class Demo_Distribute(DemoScene):
	def construct_then_fade(self):
		algebra_config['autoparenmap_mode'] = 'stupid'
		w.color = PURPLE
		eq = 3*(w+4) | 45
		T1 = eq >> distribute_().left() >> Solve(w)
		T2 = eq.copy() >> Solve(w)
		T1.play_all(self, wait_between=0.75)
		self.wait(0.5)
		self.play(ReplacementTransform(T1.mob, T2.mob, path_arc=1))
		T2.play_all(self, wait_between=0.75)



class Demo_Roots(DemoScene):
	def construct_then_fade(self):
		y.color = BLUE
		eq = cbrt(y**7-3)/5 | 1
		T = eq >> Solve(y)
		T.play_all(self, wait_between=0.5)


class Demo_Fraction(DemoScene):
	def construct_then_fade(self):
		a,b,c,d = 4,9,5,12
		frac1 = Div(a,b)
		frac2 = Div(c,d)
		exp = frac1 + frac2

		common_denominator = int(np.lcm(b,d))
		frac1_multiplier = common_denominator // b
		frac2_multiplier = common_denominator // d

		timeline = ( exp
			>> mul_(frac1_multiplier).pread('00','01')
			>> evaluate_().pread('00','01')
			>> mul_(frac2_multiplier).pread('10','11')
			>> evaluate_().pread('10','11')
			>> dist_div_add_().reverse()
			>> evaluate_().pread('0')
			>> equals_(exp, side='left')
		)
		# timeline = ( exp
		# 	>> ( mul_(frac1_multiplier).pread('00','01') | mul_(frac2_multiplier).pread('10','11') )
		# 	>> evaluate_().pread('00','01','10','11')
		# 	>> dist_div_add_().reverse()
		# 	>> evaluate_().pread('0')
		# 	>> equals_(exp, side='left')
		# )

		timeline.play_all(self, wait_between=0.4)


