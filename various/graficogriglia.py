import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 8))

# Nasconde gli assi standard del grafico per avere un foglio bianco
ax.axis('off')
ax.set_xlim(0, 120)   # Larghezza: da X=0 a X=10
ax.set_ylim(0, 120)   # Altezza: da Y=0 a Y=100
# # Disegna le 3 linee verticali (x = 1, 2, 3)
# ax.plot([1, 1], [0, 10], color='black', linewidth=1.5) # Scala A
# ax.plot([2, 2], [0, 10], color='black', linewidth=1.5) # Scala C (risultato)
# ax.plot([3, 3], [0, 10], color='black', linewidth=1.5) # Scala B

# # Aggiunge tacche ed etichette numeriche
# for y in range(0, 11):
#     # Scala A (valori da 0 a 10)
#     ax.plot([0.95, 1], [y, y], color='black')
#     ax.text(0.9, y, str(y), va='center', ha='right', fontsize=10)
    
#     # Scala B (valori da 0 a 10)
#     ax.plot([3, 3.05], [y, y], color='black')
#     ax.text(3.1, y, str(y), va='center', ha='left', fontsize=10)
    
#     # Scala C centrale (somma A + B, valori da 0 a 20)
#     ax.plot([1.97, 2.03], [y, y], color='black')
#     ax.text(2.06, y, str(y * 2), va='center', ha='left', fontsize=9, color='blue')

# # Titoli delle scale
# ax.text(1, 10.5, 'Valore A', ha='center', fontweight='bold')
# ax.text(2, 10.5, 'Somma (A+B)', ha='center', fontweight='bold', color='blue')
# ax.text(3, 10.5, 'Valore B', ha='center', fontweight='bold')
cross = 2
for x in range(1, 100, 10):
    for y in range(1, 100, 10):
        ax.plot([x-cross, x+cross], [y, y], color='black')
        ax.plot([x, x], [y-cross, y+cross], color='black')
        ax.text(x+3, y, f"({x},{y})", va='center', ha='left', fontsize=8, color='blue')

# Salva in PDF e JPG
plt.savefig("nomogramma.pdf", bbox_inches='tight')
plt.savefig("nomogramma.jpg", dpi=300, bbox_inches='tight')
plt.show()
