# Quiz originale:

x = ["a", "b", "c"]



# len(qualcosa, tipicamente liste) dà la lunghezza, in questo caso 3
# https://docs.python.org/3/library/functions.html#len
print(len(x))  

# Il quiz chiede

# Se faccio:
x.append(x)

# [1, 2, 3, ?->[1, 2, 3, ?->[1, 2, 3, ?->[1, 2, 3, ...]]]]


print(len(x)) 

# Cosa ottengo? 

# [a] -> 3
# [b] -> 4
# [c] -> errore


# Aggiunta mia

# Cosa succede se faccio 

print(
    x[3][3][3][3][3][3][3][3][3][3][3][3][3][3][3][3][3]
)

# Cosa "c'è sotto"?