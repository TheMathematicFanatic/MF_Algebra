from manimlib import *
from MF_Algebra import *


class GraphScene(Scene):
	def construct(self):
		ax = Axes(
			x_range = [-8, 8, 1],
			y_range = [-8, 8, 1],
			height = 7,
			width = 7,
		).to_edge(RIGHT)

		point = Coordinate(3,5)
		slope = Integer(2)

		problem = Tex(
			'Plot and give the equation of the line that passes through ',
			str(point),
			' and has a slope of ',
			str(slope),
			'.'
		)
		