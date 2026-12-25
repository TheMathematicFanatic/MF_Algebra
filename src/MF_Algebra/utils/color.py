# from MF_Tools.dual_compatibility import color_to_rgb, rgb_to_color
# from MF_Tools.dual_compatibility import interpolate_color_by_hsl

# manim's built in color averaging function averages them in rgb space with some kinda root mean square
# might be better to implement our own and/or use hsv space but let's try this first
# exists in both GL and CE

# Ok the built in color averaging function sucks in my opinion.
# Tried doing rgb straight average instead of rgb rms but that also sucks


# def average_color(*colors):
# 	rgbs = np.array(list(map(color_to_rgb, colors)))
# 	return rgb_to_color(rgbs.mean(0))


# Tried ManimGL's interpolate_color_by_hsl but it gave me red+blue=green lol...
# I imagine the polar average is troublesome. I guess we'll be writing our own.

# def average_color(*colors):
# 	if len(colors) == 1:
# 		return colors[0]
# 	elif len(colors) == 2:
# 		return interpolate_color_by_hsl(colors[0], colors[1], 0.5)
# 	else:
# 		raise ValueError('Temporarily sucks')


# What about RGB mean but then shift away from the r=g=b gray line? Need some vector math, could be a good idea.
# Accepting manim's native for now, which is rgb rms on manimgl and rgb straight on manimce.


def average_color(*args, **kwargs):
	from MF_Tools.dual_compatibility import average_color # lazy so it doesn't require manim unnecessarily
	return average_color(*args, **kwargs)


# Copied from ManimGL

BLUE_E = "#1C758A"
BLUE_D = "#29ABCA"
BLUE_C = "#58C4DD"
BLUE_B = "#9CDCEB"
BLUE_A = "#C7E9F1"
BLUE = BLUE_C

TEAL_E = "#49A88F"
TEAL_D = "#55C1A7"
TEAL_C = "#5CD0B3"
TEAL_B = "#76DDC0"
TEAL_A = "#ACEAD7"
TEAL = TEAL_C

GREEN_E = "#699C52"
GREEN_D = "#77B05D"
GREEN_C = "#83C167"
GREEN_B = "#A6CF8C"
GREEN_A = "#C9E2AE"
GREEN = GREEN_C

YELLOW_E = "#E8C11C"
YELLOW_D = "#F4D345"
YELLOW_C = "#FFFF00"
YELLOW_B = "#FFEA94"
YELLOW_A = "#FFF1B6"
YELLOW = YELLOW_C

GOLD_E = "#C78D46"
GOLD_D = "#E1A158"
GOLD_C = "#F0AC5F"
GOLD_B = "#F9B775"
GOLD_A = "#F7C797"
GOLD = GOLD_C

RED_E = "#CF5044"
RED_D = "#E65A4C"
RED_C = "#FC6255"
RED_B = "#FF8080"
RED_A = "#F7A1A3"
RED = RED_C

MAROON_E = "#94424F"
MAROON_D = "#A24D61"
MAROON_C = "#C55F73"
MAROON_B = "#EC92AB"
MAROON_A = "#ECABC1"
MAROON = MAROON_C

PURPLE_E = "#644172"
PURPLE_D = "#715582"
PURPLE_C = "#9A72AC"
PURPLE_B = "#B189C6"
PURPLEA = "#CAA3E8"
PURPLE = PURPLE_C

GREY_E = "#222222"
GREY_D = "#444444"
GREY_C = "#888888"
GREY_B = "#BBBBBB"
GREY_A = "#DDDDDD"
GREY = GREY_C

WHITE = "#FFFFFF"
BLACK = "#000000"
GREY_BROWN = "#736357"
DARK_BROWN = "#8B4513"
LIGHT_BROWN = "#CD853F"
PINK = "#D147BD"
LIGHT_PINK = "#DC75CD"
PURE_GREEN = "#00FF00"
ORANGE = "#FF862F"