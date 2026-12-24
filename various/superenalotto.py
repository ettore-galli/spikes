from typing import Iterable, List


def _solve_linear_system(matrix: List[List[float]], vector: List[float]) -> List[float]:
	"""Risolvi un sistema lineare con eliminazione di Gauss (pivoting parziale)."""
	n = len(vector)
	a = [row[:] for row in matrix]
	b = vector[:]

	for i in range(n):
		pivot_row = max(range(i, n), key=lambda r: abs(a[r][i]))
		if abs(a[pivot_row][i]) < 1e-12:
			raise ValueError("Sistema non risolvibile: matrice singolare.")

		if pivot_row != i:
			a[i], a[pivot_row] = a[pivot_row], a[i]
			b[i], b[pivot_row] = b[pivot_row], b[i]

		pivot = a[i][i]
		for j in range(i + 1, n):
			factor = a[j][i] / pivot
			for k in range(i, n):
				a[j][k] -= factor * a[i][k]
			b[j] -= factor * b[i]

	x = [0.0] * n
	for i in range(n - 1, -1, -1):
		s = sum(a[i][j] * x[j] for j in range(i + 1, n))
		x[i] = (b[i] - s) / a[i][i]

	return x


def predici_prossimi_5_numeri(sequenza: Iterable[float], ordine_polinomio: int) -> List[float]:
	"""
	Predice i 5 numeri successivi di una sequenza usando un polinomio.

	Parametri:
	- sequenza: valori osservati (almeno 2)
	- ordine_polinomio: grado del polinomio da usare nella regressione

	Ritorna:
	- lista di 5 valori previsti (float)
	"""
	y = [float(v) for v in sequenza]
	n = len(y)

	if n < 2:
		raise ValueError("La sequenza deve contenere almeno 2 valori.")
	if ordine_polinomio < 0:
		raise ValueError("L'ordine del polinomio deve essere >= 0.")

	# Non si può stimare un polinomio di grado >= n in modo stabile con questi dati.
	grado = min(ordine_polinomio, n - 1)
	dim = grado + 1

	x_vals = [float(i) for i in range(n)]

	# Costruzione delle equazioni normali: (X^T X) c = X^T y
	a = [[0.0 for _ in range(dim)] for _ in range(dim)]
	b = [0.0 for _ in range(dim)]

	for r in range(dim):
		for c in range(dim):
			a[r][c] = sum((x ** (r + c)) for x in x_vals)
		b[r] = sum((y_i * (x ** r)) for x, y_i in zip(x_vals, y))

	coeff = _solve_linear_system(a, b)

	def eval_poly(x: float) -> float:
		return sum(coef * (x ** p) for p, coef in enumerate(coeff))

	start = n
	return [eval_poly(float(i)) for i in range(start, start + 5)]
