"""
#https://en.wikipedia.org/wiki/Conversion_between_quaternions_and_Euler_angles

a: angle de rotation en radiant
b: angle entre l'axe de rotation et l'axe actuel(x ou y ou z)
q w=cos(a / 2)
q x = sin(a / 2) * cos(bx)
q y = sin(a / 2) * cos(by)
q z = sin(a / 2) * cos(bz)
"""

import math

# Liste des yaw (en radians)

#axe de rotation z
yaws = [2.0, 0.45, -0.15, -1.05, -1.62, 2.0, 0.75, 1.27, 0.12, -0.58, -1.57 ]

def yaw_to_quaternion(yaw):
    qw = math.cos(yaw / 2.0)
    qx = 0.0
    qy = 0.0
    qz = math.sin(yaw / 2.0)
    return qx, qy, qz, qw

# Calcul des quaternions
for i, yaw in enumerate(yaws, start=1):
    qx, qy, qz, qw = yaw_to_quaternion(yaw)
    print(f"Yaw{i} = {yaw:.2f} rad → quaternion = "
          f"({qx:.4f}, {qy:.4f}, {qz:.4f}, {qw:.4f})\n")
