from review import score, WEIGHTS, IDEA, REQUIRED, template
ok=dict(sha256='x',chosen='2',ideas={str(i):dict.fromkeys(IDEA,5) for i in range(5)},
        points=WEIGHTS,checks=dict.fromkeys(REQUIRED,True))
assert score(ok,'x')==100
assert score(dict(ok,points=dict(WEIGHTS,visual=15)),'x')==90
for bad in [template(),dict(ok,sha256='y'),dict(ok,checks={}),dict(ok,checks=dict(ok['checks'],sync=False)),
            dict(ok,points=dict(WEIGHTS,visual=14)),dict(ok,points=dict(WEIGHTS,sound=11)),
            dict(ok,ideas={**ok['ideas'],'2':dict.fromkeys(IDEA,4)}),
            dict(ok,ideas={**ok['ideas'],'2':dict(ok['ideas']['2'],proof=3)})]:
    try:score(bad,'x')
    except ValueError:continue
    raise AssertionError('Unexpected pass')
print('Offline rubric fixtures passed')
