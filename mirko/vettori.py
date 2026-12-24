import numpy as np


def vettori():
    a = [10, 20, 30, 44]
    b = [11, 19, 34, 47]
    c = [21, 19, 42, 43]

    composto = np.array([a, b, c])

    pesi = [0.2, 0.1, 0.7]

    pesato = np.dot(pesi, composto)

    print(pesato)

    atteso = [
        [2, 4, 6, 8.8],
        [1.1, 1.9, 3.4, 4.7],
        [14.7, 13.299999999999999, 29.4, 30.099999999999998],
    ]

    
    # dot([a, b, c], [x, y, z]) = a*x + b*y + c*z


if __name__ == "__main__":
    vettori()
