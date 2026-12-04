import math
from pathlib import Path

import numpy as np
import pygame
import trimesh

WIDTH, HEIGHT = 1200, 760
OBJ = Path(__file__).parent / 'assets' / 'demo_frustum.obj'
LIGHT = np.array([0.5, 1.0, 0.8]); LIGHT /= np.linalg.norm(LIGHT)
BASE = np.array([95, 165, 225])


def cube():
    """Возвращает вершины куба и треугольные грани как индексы этих вершин."""
    vertices = np.array([[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],
                         [-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]], dtype=float)
    # Каждая квадратная сторона куба разделена на два треугольника.
    faces = np.array([[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],
                      [1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]])
    return vertices, faces


def load_obj(path=OBJ):
    """Загружает OBJ, проверяет геометрию, центрирует и приводит её размер к 2."""
    # Trimesh читает геометрию файла; проверку и масштабирование делаем сами.
    mesh = trimesh.load(path, force='mesh', process=False)
    if not isinstance(mesh, trimesh.Trimesh):
        raise ValueError('OBJ does not contain a mesh')
    vertices = np.asarray(mesh.vertices, dtype=float).copy()
    faces = np.asarray(mesh.faces, dtype=int).copy()
    if vertices.ndim != 2 or vertices.shape[1] != 3 or not len(vertices) or faces.ndim != 2 or faces.shape[1] != 3 or not len(faces):
        raise ValueError('Empty or invalid mesh')
    if not np.isfinite(vertices).all() or faces.min() < 0 or faces.max() >= len(vertices):
        raise ValueError('Invalid vertices or face indices')
    # Центр ограничивающего параллелепипеда становится началом координат.
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    size = (high - low).max()
    if size < 1e-10:
        raise ValueError('Degenerate mesh')
    vertices = (vertices - (low + high) / 2) * (2 / size)
    # Хотя бы одна грань должна иметь ненулевую площадь.
    triangles = vertices[faces]
    if not np.any(np.linalg.norm(np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0]), axis=1) > 1e-10):
        raise ValueError('Mesh has no non-degenerate faces')
    return vertices, faces


def main():
    """Создаёт окно и в каждом кадре обрабатывает управление и рисует сцену."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Просмотр 3D-модели — практическая работа №7')
    font = pygame.font.SysFont('arial', 19)
    clock = pygame.time.Clock()
    builtin = cube(); model = builtin; name = 'Куб'; message = ''
    # Углы камеры и модели хранятся в радианах, radius — расстояние до центра.
    yaw, pitch, radius, angle = 0.6, 0.35, 5.0, 0.0
    perspective, wire, culling, lighting = True, False, True, True
    running = True
    while running:
        dt = clock.tick(60) / 1000
        # Управление камерой и переключение режимов визуализации.
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                # Перетаскивание вращает камеру; ограничение наклона защищает её базис.
                yaw -= event.rel[0] * 0.01
                pitch = max(-1.45, min(1.45, pitch + event.rel[1] * 0.01))
            elif event.type == pygame.MOUSEWHEEL:
                radius = max(3.2, min(12.0, radius - event.y * 0.4))
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                elif event.key == pygame.K_1: model, name, message = builtin, 'Куб', ''
                elif event.key == pygame.K_2:
                    try:
                        model = load_obj(); name = 'demo_frustum.obj'; message = ''
                    except (OSError, ValueError, IndexError, TypeError) as exc:
                        # При ошибке прежняя модель остаётся в сцене.
                        message = 'Ошибка загрузки OBJ: проверьте файл и модель'
                elif event.key == pygame.K_p: perspective = not perspective
                elif event.key == pygame.K_w: wire = not wire
                elif event.key == pygame.K_c: culling = not culling
                elif event.key == pygame.K_l: lighting = not lighting
                elif event.key == pygame.K_r:
                    yaw, pitch, radius, angle = 0.6, 0.35, 5.0, 0.0
                    perspective, wire, culling, lighting = True, False, True, True
                    model, name, message = builtin, 'Куб', ''
        # dt делает скорость вращения независимой от частоты кадров.
        keys = pygame.key.get_pressed()
        angle += (keys[pygame.K_d] - keys[pygame.K_a]) * dt
        cs, sn = math.cos(angle), math.sin(angle)
        rotation = np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]])
        vertices, faces = model
        # Исходные вершины сохраняются: поворот каждый кадр считается заново.
        world = vertices @ rotation.T
        # Положение камеры на сфере вокруг начала координат определяется углами и радиусом.
        camera = radius * np.array([math.sin(yaw)*math.cos(pitch), math.sin(pitch), math.cos(yaw)*math.cos(pitch)])
        # Три взаимно перпендикулярные оси камеры: вперёд, вправо и вверх.
        forward = -camera / radius
        right = np.cross(forward, [0,1,0]); right /= np.linalg.norm(right)
        up = np.cross(right, forward)
        # Проецируем смещение от камеры на её оси и получаем глубину точек.
        relative = world - camera
        depth = relative @ forward
        x, y = relative @ right, relative @ up
        # В перспективе масштаб уменьшается с глубиной, в ортографии постоянен.
        scale = 650 / np.maximum(depth, 1e-6) if perspective else np.full(len(depth), 130.0)
        # Смещаем сцену вправо от панели и меняем знак Y для экранных координат.
        projected = np.column_stack((760 + x*scale, HEIGHT/2 - y*scale))
        screen.fill((18, 23, 33))
        triangles = []
        for face in faces:
            # Нормаль грани получаем векторным произведением двух её рёбер.
            points = world[face]
            normal = np.cross(points[1]-points[0], points[2]-points[0])
            length = np.linalg.norm(normal)
            if length < 1e-10 or np.any(depth[face] <= 0.05): continue
            normal /= length
            # Скалярное произведение показывает, направлена ли грань к камере.
            if culling and np.dot(normal, camera - points.mean(axis=0)) <= 0: continue
            # Фоновый свет и угол к источнику определяют единый цвет грани.
            intensity = 0.25 + 0.75 * max(0.0, float(np.dot(normal, LIGHT))) if lighting else 1.0
            color = tuple(np.clip(BASE * intensity, 0, 255).astype(int))
            triangles.append((float(depth[face].mean()), projected[face], color))
        # Алгоритм художника: сначала дальние грани, затем ближние.
        for _, points, color in sorted(triangles, key=lambda item: item[0], reverse=True):
            coords = [tuple(map(int, p)) for p in points]
            if wire:
                pygame.draw.polygon(screen, (145, 210, 255), coords, 1)
            else:
                pygame.draw.polygon(screen, color, coords)
                pygame.draw.polygon(screen, (35, 55, 75), coords, 1)
        pygame.draw.rect(screen, (28, 36, 50), (0, 0, 370, HEIGHT))
        lines = ['ПРОСМОТР 3D-МОДЕЛИ', '', f'Модель: {name}', f'Вершины: {len(vertices)}   Грани: {len(faces)}',
                 f'Проекция: {"перспективная" if perspective else "ортографическая"}',
                 f'Режим: {"каркас" if wire else "заливка"}', f'Отсечение: {"вкл." if culling else "выкл."}',
                 f'Освещение: {"вкл." if lighting else "выкл."}', f'Азимут: {math.degrees(yaw):.1f}  Наклон: {math.degrees(pitch):.1f}',
                 f'Расстояние: {radius:.1f}   FPS: {clock.get_fps():.0f}', '',
                 'ЛКМ: камера   Колесо: расстояние', 'A / D: поворот модели', '1: куб   2: загрузить OBJ',
                 'P: проекция   W: каркас / заливка', 'C: отсечение   L: освещение', 'R: сброс   Esc: выход', '', message]
        for i, line in enumerate(lines):
            screen.blit(font.render(line, True, (225, 233, 245) if i != len(lines)-1 else (255, 135, 135)), (18, 20 + i*29))
        pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
