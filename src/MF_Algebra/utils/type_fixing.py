from .config import algebra_config
import math



def Smarten(input):
	if input is None:
		return None

	from .base_class import MF_Base
	if isinstance(input, MF_Base):
		return input.copy() #TODO should this really copy? why or why not?

	if isinstance(input, bool):
		# must come before int because bool is a subclass of int
		from ..logic.booleans import Boolean
		return Boolean(input)

	if isinstance(input, int):
		from ..expressions.numbers.integer import Integer
		return Integer(input)

	if isinstance(input, float):
		if input == math.inf:
			from ..calculus.limits import inf
			return inf
		if input == math.nan:
			return None
		from math import isclose
		if isclose(input, round(input), rel_tol=0, abs_tol=algebra_config['integer_tolerance']):
			from ..expressions.numbers.integer import Integer
			return Integer(round(input))
		from ..expressions.numbers.real import Real
		return Real(input)

	if isinstance(input, complex):
		from ..expressions.numbers.complex import Complex
		return Complex(input)

	if isinstance(input, tuple):
		from ..expressions.combiners.sequences import Coordinate
		return Coordinate(*input)

	if input is ...:
		from ..expressions.variables import dots
		return dots

	from decimal import Decimal
	if isinstance(input, Decimal):
		return Smarten(float(input))

	from fractions import Fraction
	if isinstance(input, Fraction):
		from ..expressions.numbers.rational import Rational
		return Rational(input.numerator, input.denominator)

	raise NotImplementedError(f"Unsupported type {type(input)}")


