import numpy as np

def camera_coordinates(points, yaw, pitch, radius):
    """Переводит точки в координаты орбитальной камеры: вправо, вверх и в глубину."""
    if not np.isfinite([yaw, pitch, radius]).all() or radius <= 0:
        raise ValueError("Camera parameters must be finite and radius positive")
    # Углы задают положение камеры на сфере вокруг начала координат.
    y, p = np.radians([yaw, np.clip(pitch, -80, 80)])
    # Радиус определяет расстояние от камеры до начала координат.
    position = radius * np.array([np.sin(y)*np.cos(p), np.sin(p), np.cos(y)*np.cos(p)])
    # Базис камеры направлен к началу координат.
    forward = -position / np.linalg.norm(position)
    right = np.cross(forward, [0., 1., 0.])
    norm = np.linalg.norm(right)
    # При параллельных направлениях невозможно построить горизонтальную ось камеры.
    if norm < 1e-9:
        raise ValueError("Camera direction is parallel to the up vector")
    right /= norm
    up = np.cross(right, forward)
    # Проекции смещения точки на оси камеры дают её координаты в системе камеры.
    relative = np.asarray(points, dtype=float) - position
    return np.column_stack((relative @ right, relative @ up, relative @ forward))
