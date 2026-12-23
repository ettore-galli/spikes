def f(x=[]):
    x.append(1)
    return x

def g(x=1):
    x += 1
    return x

for _ in range(5):
    print(f(), id(f()))
    print(g(), id(g()))