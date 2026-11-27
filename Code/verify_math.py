"""Independent check of every number shown in the Linear Transformations video."""
from fractions import Fraction as F
import math

A = [[2, -1], [1, 1]]


def mul(M, v):
    return [M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1]]


def det(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


# columns are the images of the basis vectors
assert mul(A, [1, 0]) == [2, 1]
assert mul(A, [0, 1]) == [-1, 1]
print("T(i) = (2, 1), T(j) = (-1, 1): columns of A  ok")

# worked example
v = [1, 2]
Av = mul(A, v)
combo = [1 * 2 + 2 * (-1), 1 * 1 + 2 * 1]          # 1*T(i) + 2*T(j)
assert Av == combo == [0, 3]
print("A v = 1*(2,1) + 2*(-1,1) = (2,1) + (-2,2) = (0,3)  ok")
# intermediate step points used in the animation: T(1,0)=(2,1), T(1,1)=(1,2), T(1,2)=(0,3)
assert mul(A, [1, 1]) == [1, 2] and mul(A, [1, 2]) == [0, 3]
print("tip-to-tail steps land at (2,1) -> (1,2) -> (0,3)  ok")
assert math.isclose(math.hypot(*v), math.sqrt(5)) and math.hypot(*Av) == 3
print(f"|v| = sqrt(5) = {math.hypot(*v):.2f}, |Av| = 3  ok")

# linearity spot check
u, w, c = [3, -1], [-2, 5], F(7, 3)
assert mul(A, [u[0] + w[0], u[1] + w[1]]) == [a + b for a, b in zip(mul(A, u), mul(A, w))]
assert mul(A, [c * u[0], c * u[1]]) == [c * a for a in mul(A, u)]
print("T(u+w) = T(u)+T(w) and T(cu) = cT(u)  ok")

# determinant = area of parallelogram on (2,1), (-1,1)
assert det(A) == 3
shoelace = abs((0 * 1 - 2 * 0) + (2 * 2 - 1 * 1) + (1 * 1 - (-1) * 2) + ((-1) * 0 - 0 * 1)) / 2
assert shoelace == 3
print("det A = 2*1 - (-1)*1 = 3 = shoelace area of (0,0),(2,1),(1,2),(-1,1)  ok")
# orientation: angle of T(j) is counter-clockwise from T(i)
cross = 2 * 1 - 1 * (-1)
assert cross > 0
print("cross(T(i), T(j)) = 3 > 0: orientation kept  ok")

# gallery
gallery = {"rotation 90": [[0, -1], [1, 0]], "shear": [[1, 1], [0, 1]],
           "reflection": [[1, 0], [0, -1]], "projection": [[1, 0], [0, 0]]}
expected = {"rotation 90": 1, "shear": 1, "reflection": -1, "projection": 0}
for name, M in gallery.items():
    assert det(M) == expected[name], name
    print(f"det({name}) = {det(M)}  ok")
print("ALL CHECKS PASSED")
