import numpy as np
import pygame
from settings import VIEW, WIDTH, HEIGHT
from camera import camera_coordinates
from projection import project
from transforms3d import rotation_y, transform_vertices

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont('arial', 21)
        self.small = pygame.font.SysFont('arial', 17)
        self.title = pygame.font.SysFont('arial', 23)

    def draw(self, model, name, mode, yaw, pitch, radius, angle, fps):
        """Рисует оси, каркас выбранной модели и панель параметров."""
        self.screen.fill((239, 242, 248))
        pygame.draw.rect(self.screen, (250, 251, 254), VIEW)
        pygame.draw.rect(self.screen, (190, 199, 215), VIEW, 1)
        x, y, w, h = VIEW
        center = (x + w/2, y + h/2)
        # Для двух проекций подобраны разные масштабы отображения.
        scale = 150 if mode == 'Orthographic' else 850
        def projected(points):
            return project(camera_coordinates(points, yaw, pitch, radius), center, mode, scale)
        # Ограничиваем рисование областью просмотра и восстанавливаем её после сцены.
        old_clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(VIEW))
        # Оси остаются неподвижными в мировой системе при вращении модели.
        axes = projected(np.array([[0,0,0], [2,0,0], [0,2,0], [0,0,2]], dtype=float))
        for i, (color, label) in enumerate([((220,75,75),'X'), ((50,160,90),'Y'), ((60,105,220),'Z')], 1):
            if np.isfinite(axes[[0, i]]).all():
                pygame.draw.line(self.screen, color, axes[0], axes[i], 2)
                self.screen.blit(self.small.render(label, True, color), axes[i])
        # Сначала вращаем модель, затем переводим её вершины на экран.
        vertices = transform_vertices(model['vertices'], rotation_y(angle))
        points = projected(vertices)
        for a, b in model['edges']:
            # Ребро рисуется только при допустимой проекции обоих концов.
            if np.isfinite(points[[a,b]]).all():
                pygame.draw.line(self.screen, (40, 58, 99), points[a], points[b], 3)
        self.screen.set_clip(old_clip)
        # Панель рисуется уже за пределами области трёхмерной сцены.
        x, y = 865, 45
        object_name = {'Cube': 'Куб', 'Pyramid': 'Пирамида'}[name]
        projection_name = {'Perspective': 'Перспективная', 'Orthographic': 'Ортографическая'}[mode]
        lines = [('ПРОСМОТР 3D-МОДЕЛИ', self.title), ('', self.font),
                 (f'Объект: {object_name}', self.font), (f'Проекция: {projection_name}', self.font),
                 (f'Азимут: {yaw:.1f}°', self.font), (f'Наклон: {pitch:.1f}°', self.font),
                 (f'Расстояние: {radius:.1f}', self.font), (f'Поворот Y: {angle:.1f}°', self.font),
                 (f'FPS: {fps:.0f}', self.font), ('', self.font), ('УПРАВЛЕНИЕ', self.title),
                 ('1 / 2: куб / пирамида', self.small), ('ЛКМ + движение: камера', self.small),
                 ('Колесо мыши: расстояние', self.small), ('A / D: поворот модели', self.small),
                 ('P: сменить проекцию', self.small), ('R: сброс', self.small), ('Esc: выход', self.small)]
        for line, font in lines:
            self.screen.blit(font.render(line, True, (38, 47, 65)), (x, y))
            y += 30 if font != self.small else 25
        pygame.display.flip()
