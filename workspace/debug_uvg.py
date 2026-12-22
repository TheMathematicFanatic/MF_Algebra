from MF_Algebra import five, Evaluate, Expression, Action

T = five+0.4+9.3 >> Evaluate()

expA:Expression = T.expressions[0] # 5 + 0.4 + 9.3
expB:Expression = T.expressions[1] # 5.4 + 9.3
act:Action = T.actions[0]

admap = act.get_addressmap(expA)
glyphmap = act.get_glyphmap(expA, expB, admap)
uvg = act.get_universal_glyphmap(expA, include_unmentioned=False)
uvg_wrong = act.get_universal_glyphmap(expA) # Corrected!
# Bug was trusting set to be sorted :)
None