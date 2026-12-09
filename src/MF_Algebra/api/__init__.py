import sys
if sys.implementation.name == 'micropython':
	from .micropython_compatibility import *


from .api_core import decide_api_mode_from_env

api_mode = decide_api_mode_from_env()

if api_mode == 'ManimGL':
	from .ManimGL import *

if api_mode == 'ManimCE':
	from .ManimCE import *

if api_mode == 'Web':
	from .Web import *

if api_mode == 'Blender':
	from .Blender import *

if api_mode == 'Empty':
	from .Empty import *





