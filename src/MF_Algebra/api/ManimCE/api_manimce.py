from ..api_core import MobHolderBase
from ...utils.tex_strings import add_spaces_around_brackets
from ...utils.config import algebra_config
import manim
import MF_Tools

MF_Tools.normalize_tex_svg_globally()
template = manim.TexTemplate()
template.add_to_preamble(MF_Tools.LOGRAD)
manim.TexTemplate.set_default(tex_template=template)


# Universal to ManimCE mapping
Scene = manim.Scene
Tex = manim.MathTex #
VGroup = manim.VGroup
Write = manim.Write
Create = manim.Create #
Uncreate = manim.Uncreate
FadeIn = manim.FadeIn
FadeOut = manim.FadeOut
UP = manim.UP
DOWN = manim.DOWN
LEFT = manim.LEFT
RIGHT = manim.RIGHT
PI = manim.PI
TAU = manim.TAU
TransformByGlyphMap = MF_Tools.TransformByGlyphMap
TransformMatchingTex = manim.TransformMatchingTex
AnimationGroup = manim.AnimationGroup


# MobHolder, will behave like a mobject
class MobHolder(MobHolderBase):
	@classmethod
	def get_mob_from_expression(cls, exp) -> manim.MathTex:
		latex = add_spaces_around_brackets(str(exp))
		mob = Tex(latex)
		mob.scale(algebra_config['global_mob_scale'])
		return mob

	def __getitem__(self, key):
		return self.mobject[0][key]

	def set_colors_by_glyph(self, glyph_color_dict):
		for g,color in glyph_color_dict.items():
			self.mobject[0][g].set_color(color)
		return self

	def __len__(self):
		return len(self.mobject[0])
