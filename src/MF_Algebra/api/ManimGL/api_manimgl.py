from ..api_core import MobHolderBase
from ...utils.tex_strings import add_spaces_around_brackets
from ...utils.config import algebra_config
import manimlib
import MF_Tools

MF_Tools.normalize_tex_svg_globally()
from functools import partialmethod
manimlib.Tex.__init__ = partialmethod(manimlib.Tex.__init__, additional_preamble=MF_Tools.LOGRAD)


# Universal to ManimGL mapping
#Scene = manimlib.Scene
Tex = manimlib.Tex #
VGroup = manimlib.VGroup
Write = manimlib.Write
Create = manimlib.ShowCreation #
Uncreate = manimlib.Uncreate
FadeIn = manimlib.FadeIn
FadeOut = manimlib.FadeOut
UP = manimlib.UP
DOWN = manimlib.DOWN
LEFT = manimlib.LEFT
RIGHT = manimlib.RIGHT
PI = manimlib.PI
TAU = manimlib.TAU
TransformByGlyphMap = MF_Tools.TransformByGlyphMap
TransformMatchingTex = manimlib.TransformMatchingTex
AnimationGroup = manimlib.AnimationGroup


# MobHolder, will behave like a mobject
class MobHolder(MobHolderBase):
	@classmethod
	def get_mob_from_expression(cls, exp) -> manimlib.Tex:
		latex = add_spaces_around_brackets(str(exp))
		mob = Tex(latex)
		mob.scale(algebra_config['global_mob_scale'])
		return mob

	def __getitem__(self, key):
		return self.mobject[key]

	def set_colors_by_glyph(self, glyph_color_dict):
		for g,color in glyph_color_dict.items():
			self.mobject[g].set_color(color)
		return self

	def __len__(self):
		return len(self.mobject)


class Scene(manimlib.Scene):
	# I'm not sure about exp.mob and whether that should be a MobHolder or a Mobject itself
	# Because I want to do exp.mob.set_color and stuff but also scene.add(exp.mob) yfm?
	# This would unify I thought but it doesn't quite work
	def add(self, *mobjects):
		super().add(*[mob.mobject if isinstance(mob, MobHolder) else mob for mob in mobjects])
		return self
	







