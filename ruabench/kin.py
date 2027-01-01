"""Kinematics of the Panda arm of the benchmark: forward kinematics of panda_hand in the base frame and a damped least squares inverse."""
import math
import numpy as np
try:
    from numba import njit
except ImportError:                                                 # slower, same result
    njit = lambda *a, **k: (a[0] if a and callable(a[0]) else lambda f: f)
H = math.pi / 2
DH = np.array([(0, .333, 0), (0, 0, -H), (0, .316, H), (.0825, 0, H), (-.0825, .384, -H), (0, 0, H), (.088, 0, H)])   # Craig: a, d, alpha
REST = np.array([0, -.569, 0, -2.81, 0, 3.037, .741])               # start posture of the benchmark
DOWN = np.array([0, -.2, 0, -2.2, 0, 2., .785])                     # posture that the free joint is drawn towards: elbow up, hand down


@njit(cache=True)
def fk(q):
    """Rotation and position of panda_hand, and the 6x7 Jacobian."""
    R = np.eye(3); p = np.zeros(3); Z = np.zeros((7, 3)); P = np.zeros((7, 3)); J = np.zeros((6, 7))
    for i in range(7):
        a, d, al = DH[i]; ca, sa, c, s = math.cos(al), math.sin(al), math.cos(q[i]), math.sin(q[i])
        p = p + R[:, 0] * a
        R = R @ np.array([[c, -s, 0.], [s * ca, c * ca, -sa], [s * sa, c * sa, ca]]); p = p + R[:, 2] * d
        Z[i] = R[:, 2]; P[i] = p
    p = p + R[:, 2] * .107; k = math.sqrt(.5)
    for i in range(7):
        r = p - P[i]; z = Z[i]
        J[0, i], J[1, i], J[2, i] = z[1] * r[2] - z[2] * r[1], z[2] * r[0] - z[0] * r[2], z[0] * r[1] - z[1] * r[0]; J[3:, i] = z
    return R @ np.array([[k, k, 0.], [-k, k, 0.], [0., 0., 1.]]), p, J


@njit(cache=True)
def ik(p, R, q, lo, hi, iters=60):
    """Joint angles for the pose, found from the present joint angles q (or as near as the arm gets), and the distance that is left."""
    q = q.copy(); n = 0.
    for it in range(iters):
        R0, p0, J = fk(q); dp = p - p0; E = R @ R0.T
        w = np.array([E[2, 1] - E[1, 2], E[0, 2] - E[2, 0], E[1, 0] - E[0, 1]]) / 2; s = math.sqrt((w * w).sum()); c = (E[0, 0] + E[1, 1] + E[2, 2] - 1) / 2
        w = w * (math.atan2(s, c) / s if s > 1e-9 else 1.); n = math.sqrt((dp * dp).sum()); m = math.sqrt((w * w).sum()); e = np.zeros(6)
        e[:3] = dp * min(1., .15 / (n + 1e-12)); e[3:] = w * min(1., .5 / (m + 1e-12)); W = np.ones(7)
        for k in range(3):                                          # joints that would leave their range are held
            Jw = J * W; G = (W * J).T @ np.linalg.inv(Jw @ Jw.T + 1e-4 * np.eye(6)); dq = G @ e + W * ((np.eye(7) - G @ J) @ (DOWN - q)) * .3; x = q + dq; out = False
            for j in range(7):
                if W[j] > 0 and ((x[j] < lo[j] and dq[j] < 0 and q[j] <= lo[j] + 1e-9) or (x[j] > hi[j] and dq[j] > 0 and q[j] >= hi[j] - 1e-9)):
                    W[j] = 0.; out = True
            if not out:
                break
        q1 = np.minimum(hi, np.maximum(lo, q + np.minimum(.4, np.maximum(-.4, dq)))); done = n < 1e-4 and m < 1e-3 and np.abs(q1 - q).max() < 3e-3; q = q1
        if done:
            break
    return q, n


def rotation(q):
    w, x, y, z = np.asarray(q, float) / math.sqrt(sum(float(v) ** 2 for v in q))
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
