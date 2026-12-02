import math
import numpy as np


def translation(tx, ty):
    """Матрица переноса 3x3."""
    # Последний столбец содержит смещение по двум осям.
    return np.array([
        [1.0, 0.0, float(tx)],
        [0.0, 1.0, float(ty)],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def scale(sx, sy):
    """Матрица масштабирования 3x3."""
    return np.array([
        [float(sx), 0.0, 0.0],
        [0.0, float(sy), 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def rotation(angle_degrees):
    """Матрица поворота 3x3.
    Положительный угол = поворот по часовой стрелке (Y вниз).
    """
    angle = math.radians(angle_degrees)
    c, s = math.cos(angle), math.sin(angle)
    return np.array([
        [c, -s, 0.0],
        [s,  c, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def reflection_x():
    """Отражение относительно вертикальной оси"""
    return np.array([
        [-1.0, 0.0, 0.0],
        [ 0.0, 1.0, 0.0],
        [ 0.0, 0.0, 1.0],
    ], dtype=float)


def reflection_y():
    """Отражение относительно горизонтальной оси"""
    return np.array([
        [ 1.0, 0.0, 0.0],
        [ 0.0,-1.0, 0.0],
        [ 0.0, 0.0, 1.0],
    ], dtype=float)


def shear(kx, ky):
    """Матрица сдвига 3x3."""
    return np.array([
        [1.0, float(kx), 0.0],
        [float(ky), 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def around_pivot(transform_matrix, pivot):
    """Поворот/масштабирование вокруг опорной точки pivot"""
    px, py = pivot
    # Переносим pivot в начало, применяем преобразование и переносим обратно.
    T_pos = translation(px, py)
    T_neg = translation(-px, -py)
    return T_pos @ transform_matrix @ T_neg


def transform_points(points, matrix):
    """Преобразует массив точек Nx2 через матрицу 3x3. Возвращает массив Nx2."""
    n = len(points)
    ones = np.ones((n, 1), dtype=float)
    points_h = np.hstack((points, ones))         
    # Вершины представлены строками, поэтому перед умножением транспонируем массив.
    transformed_h = (matrix @ points_h.T).T        
    return transformed_h[:, :2]                   


def invert_matrix(matrix):
    """Возвращает обратную матрицу или None, если вырожденная."""
    try:
        det = np.linalg.det(matrix)
        # Почти вырожденную матрицу тоже считаем необратимой.
        if abs(det) < 1e-9:
            return None
        return np.linalg.inv(matrix)
    except np.linalg.LinAlgError:
        return None


def point_in_polygon(point, polygon):
    """Ray casting: проверка попадания точки в многоугольник. polygon — массив Nx2"""
    x, y = point
    n = len(polygon)
    inside = False
    j = n - 1
    # Каждое пересечение луча с ребром меняет признак нахождения внутри.
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        # Рассматриваем только рёбра, которые пересекают горизонталь точки.
        if ((yi > y) != (yj > y)):
            # Находим X точки пересечения луча с текущим ребром.
            x_intersect = xj + (y - yj) * (xi - xj) / (yi - yj)
            if x < x_intersect:
                inside = not inside
        j = i
    return inside
