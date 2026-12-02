import numpy as np

def project(points, center, mode, scale=180.0, near=0.1):
    """Project camera coordinates; invalid points are NaN and must not be drawn."""
    if mode not in ("Orthographic", "Perspective") or scale <= 0 or near <= 0:
        raise ValueError("Invalid projection parameters")
    points = np.asarray(points, dtype=float)
    # Глубина должна быть положительной и находиться дальше ближней плоскости.
    # Отбрасываем точки за ближней плоскостью до деления на глубину.
    valid = np.isfinite(points).all(axis=1) & (points[:, 2] > near)
    # NaN помечает точки, которые отрисовщик должен пропустить.
    result = np.full((len(points), 2), np.nan)
    factor = np.full(valid.sum(), scale, dtype=float)
    if mode == "Perspective":
        # При перспективе удалённые точки располагаются ближе к центру экрана.
        factor /= points[valid, 2]
    # Смещаем начало проекции в центр области просмотра.
    result[valid, 0] = center[0] + points[valid, 0] * factor
    # Экранная ось Y направлена вниз, поэтому знак меняется.
    result[valid, 1] = center[1] - points[valid, 1] * factor
    return result

