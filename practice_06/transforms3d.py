import numpy as np

def rotation_y(degrees):
    """Создаёт матрицу поворота модели вокруг оси Y."""
    # Строим матрицу поворота вокруг вертикальной оси Y в однородных координатах.
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c,0,s,0], [0,1,0,0], [-s,0,c,0], [0,0,0,1]], dtype=float)

def transform_vertices(vertices, matrix):
    """Применяет матрицу 4×4 к вершинам, не изменяя исходную модель."""
    points = np.asarray(vertices, dtype=float)
    # Однородная координата позволяет применять матрицу 4×4.
    homogeneous = np.column_stack((points, np.ones(len(points))))
    return (matrix @ homogeneous.T).T[:, :3]
