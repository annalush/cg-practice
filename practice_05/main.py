import pygame
import sys
import numpy as np

from settings import *
from transformations import (
    translation, scale, rotation, reflection_x, reflection_y,
    shear, around_pivot, transform_points, invert_matrix,
    point_in_polygon,
)
from objects import create_house
from renderer import Renderer


class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Affine Transform Studio")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)

        self.running = True

        self.polygons = create_house()

        # Параметры меняются при вводе, исходные координаты вершин не меняются.
        self.params = {
            'tx': DEFAULT_TX,
            'ty': DEFAULT_TY,
            'angle': DEFAULT_ANGLE,
            'sx': DEFAULT_SX,
            'sy': DEFAULT_SY,
            'shear_x': DEFAULT_SHEAR_X,
            'shear_y': DEFAULT_SHEAR_Y,
            'reflect_x': DEFAULT_REFLECT_X,
            'reflect_y': DEFAULT_REFLECT_Y,
            'pivot_x': DEFAULT_PIVOT_X,
            'pivot_y': DEFAULT_PIVOT_Y,
            'selected': False,
        }

        self.mode = 'T@R'

        # Начало координат в экранной системе 
        self.origin_x = GRID_AREA_X + GRID_AREA_WIDTH // 2
        self.origin_y = GRID_AREA_Y + GRID_AREA_HEIGHT // 2

        # Для ввода pivot через мышь
        self.pivot_mode = False

    def compute_world_matrix(self):
        T_obj = translation(self.params['tx'], self.params['ty'])

        # Локальные преобразования
        # Отдельные матрицы удобно комбинировать и отображать в итоговом результате.
        R = rotation(self.params['angle'])
        S = scale(self.params['sx'], self.params['sy'])
        H = shear(self.params['shear_x'], self.params['shear_y'])

        Fx = reflection_x() if self.params['reflect_x'] else np.eye(3)
        # Выключенное отражение заменяется единичной матрицей.
        Fy = reflection_y() if self.params['reflect_y'] else np.eye(3)

        # Поворот вокруг pivot
        R_pivot = around_pivot(R, (self.params['pivot_x'], self.params['pivot_y']))

        # Локальная матрица: отражение -> масштаб -> shear -> поворот вокруг pivot
        L = R_pivot @ H @ S @ Fy @ Fx

        # Режим композиции переноса и поворота
        if self.mode == 'T@R':
            M_world = T_obj @ L
        else:  # 'R@T'
            M_world = L @ T_obj

        return M_world

    def local_to_screen(self, local_point):
        """Переводит локальную точку в экранную."""
        M = self.compute_world_matrix()
        # Единица в третьей координате позволяет учесть перенос матрицей.
        p_h = np.array([local_point[0], local_point[1], 1.0])
        world = M @ p_h
        screen_x = self.origin_x + world[0]
        screen_y = self.origin_y + world[1]
        return np.array([screen_x, screen_y])

    def screen_to_local(self, screen_point):
        """Переводит экранную точку в локальную через обратную матрицу."""
        M = self.compute_world_matrix()
        # Переводим экранную в мировую
        world_x = screen_point[0] - self.origin_x
        world_y = screen_point[1] - self.origin_y
        world_h = np.array([world_x, world_y, 1.0])

        M_inv = invert_matrix(M)
        if M_inv is None:
            # Для вырожденной матрицы невозможно надёжно выполнить обратный переход.
            return None

        local_h = M_inv @ world_h
        # Последняя однородная координата для аффинной матрицы равна единице.
        return np.array([local_h[0], local_h[1]])

    def check_selection(self, screen_point):
        # Сравниваем локальную точку с исходными полигонами, не меняя их вершины.
        local_point = self.screen_to_local(screen_point)
        if local_point is None:
            return False

        for poly in self.polygons:
            # Достаточно попадания хотя бы в один многоугольник домика.
            if point_in_polygon(local_point, poly['vertices']):
                return True
        return False

    def reset_params(self):
        # Возвращаем параметры, режим композиции и состояние выделения.
        self.mode = 'T@R'
        self.pivot_mode = False
        self.params.update({
            'tx': DEFAULT_TX,
            'ty': DEFAULT_TY,
            'angle': DEFAULT_ANGLE,
            'sx': DEFAULT_SX,
            'sy': DEFAULT_SY,
            'shear_x': DEFAULT_SHEAR_X,
            'shear_y': DEFAULT_SHEAR_Y,
            'reflect_x': DEFAULT_REFLECT_X,
            'reflect_y': DEFAULT_REFLECT_Y,
            'pivot_x': DEFAULT_PIVOT_X,
            'pivot_y': DEFAULT_PIVOT_Y,
            'selected': False,
        })

    def clamp_scale(self, value):
        # Не допускаем слишком малого или слишком большого масштаба.
        return max(SCALE_MIN, min(SCALE_MAX, value))

    def clamp_shear(self, value):
        return max(SHEAR_MIN, min(SHEAR_MAX, value))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                # Разовые переключатели обрабатываются по событию нажатия.
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif event.key == pygame.K_r:
                    self.reset_params()

                elif event.key == pygame.K_m:
                    # Порядок матриц меняет порядок применения преобразований.
                    self.mode = 'R@T' if self.mode == 'T@R' else 'T@R'

                elif event.key == pygame.K_h:
                    self.params['reflect_x'] = not self.params['reflect_x']

                elif event.key == pygame.K_v:
                    self.params['reflect_y'] = not self.params['reflect_y']

                elif event.key == pygame.K_p:
                    self.pivot_mode = True

            elif event.type == pygame.KEYUP:
                # Режим выбора опорной точки действует только пока удерживается P.
                if event.key == pygame.K_p:
                    self.pivot_mode = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    screen_pos = np.array(event.pos, dtype=float)

                    if self.pivot_mode:
                        pivot = screen_pos - np.array([self.origin_x, self.origin_y])
                        if self.mode == 'T@R':
                            pivot -= np.array([self.params['tx'], self.params['ty']])
                        self.params['pivot_x'], self.params['pivot_y'] = pivot
                    else:
                        # Проверка выделения объекта
                        self.params['selected'] = self.check_selection(screen_pos)

    def update(self, dt):
        """Непрерывное управление с учётом dt."""
        keys = pygame.key.get_pressed()

        # Перенос
        if keys[pygame.K_LEFT]:
            self.params['tx'] -= MOVE_SPEED * dt
        if keys[pygame.K_RIGHT]:
            self.params['tx'] += MOVE_SPEED * dt
        if keys[pygame.K_UP]:
            self.params['ty'] -= MOVE_SPEED * dt
        if keys[pygame.K_DOWN]:
            self.params['ty'] += MOVE_SPEED * dt

        # Поворот
        if keys[pygame.K_q]:
            self.params['angle'] -= ROTATION_SPEED * dt
        if keys[pygame.K_e]:
            self.params['angle'] += ROTATION_SPEED * dt

        # Масштаб X
        if keys[pygame.K_z]:
            self.params['sx'] = self.clamp_scale(
                self.params['sx'] - SCALE_SPEED * dt
            )
        if keys[pygame.K_x]:
            self.params['sx'] = self.clamp_scale(
                self.params['sx'] + SCALE_SPEED * dt
            )

        # Масштаб Y
        if keys[pygame.K_a]:
            self.params['sy'] = self.clamp_scale(
                self.params['sy'] - SCALE_SPEED * dt
            )
        if keys[pygame.K_d]:
            self.params['sy'] = self.clamp_scale(
                self.params['sy'] + SCALE_SPEED * dt
            )

        # Shear X
        if keys[pygame.K_j]:
            self.params['shear_x'] = self.clamp_shear(
                self.params['shear_x'] - SHEAR_SPEED * dt
            )
        if keys[pygame.K_l]:
            self.params['shear_x'] = self.clamp_shear(
                self.params['shear_x'] + SHEAR_SPEED * dt
            )

        # Shear Y
        if keys[pygame.K_u]:
            self.params['shear_y'] = self.clamp_shear(
                self.params['shear_y'] - SHEAR_SPEED * dt
            )
        if keys[pygame.K_o]:
            self.params['shear_y'] = self.clamp_shear(
                self.params['shear_y'] + SHEAR_SPEED * dt
            )

    def draw(self):
        self.renderer.draw_background()

        # Сетка и оси
        self.renderer.draw_grid(self.origin_x, self.origin_y)

        M_world = self.compute_world_matrix()

        # Преобразованный объект
        for poly in self.polygons:
            # Каждый кадр преобразуем исходные вершины, избегая накопления ошибок.
            transformed = transform_points(poly['vertices'], M_world)
            screen_pts = []
            for v in transformed:
                # Мировое начало совмещаем с центром рабочей области.
                sx = self.origin_x + v[0]
                sy = self.origin_y + v[1]
                screen_pts.append([sx, sy])
            self.renderer.draw_polygon(screen_pts, poly['color'])
            if self.params['selected']:
                self.renderer.draw_polygon(screen_pts, COLOR_TRANSFORMED_SELECTED, width=3)

        # Исходный контур поверх заливки виден и при совпадении фигур.
        for poly in self.polygons:
            screen_pts = [(self.origin_x + v[0], self.origin_y + v[1])
                          for v in poly['vertices']]
            self.renderer.draw_polygon(screen_pts, COLOR_ORIGINAL, width=2)

        pivot_screen = np.array([
            self.origin_x + self.params['pivot_x'],
            self.origin_y + self.params['pivot_y'],
        ])
        if self.mode == 'T@R':
            pivot_screen += np.array([self.params['tx'], self.params['ty']])
        self.renderer.draw_pivot(pivot_screen)

        # Панель параметров
        self.renderer.draw_panel(self.params, M_world, self.mode)

        pygame.display.flip()

    def run(self):
        try:
            while self.running:
                # События переключают режимы, update обрабатывает удерживаемые клавиши.
                dt = self.clock.tick(FPS) / 1000.0
                self.handle_events()
                self.update(dt)
                self.draw()
        finally:
            pygame.quit()
            sys.exit()


def main():
    app = App()
    app.run()


if __name__ == '__main__':
    main()
