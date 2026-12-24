x = [1, 2, 3]

y = x

assert y == [1, 2, 3]

# <-----
print(id(x), id(y))

# ---------------------

y.append(4)

assert x == [1, 2, 3, 4]
assert y == [1, 2, 3, 4]


z = ["broccoli", "patate", "carote"]

x = z


assert x == ["broccoli", "patate", "carote"]
# assert y==["broccoli", "patate", "carote"]

print(y)

# ---------------------

a = (1, 2, 3)

b = a

print(id(a), id(b))  # Pmi ricordo a mente che sono diversi


# ----------------------

#         0.   1.   2.   3.   4.   5.   6.   7.      
elenco = ["a", "b", "c", "d", "e", "f", "g", "h"]

 