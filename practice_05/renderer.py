import pygame
import numpy as np
from settings import *
from transformations import transform_points


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 22)
        self.small_font = pygame.font.Font(None, 18)
        self.title_font = pygame.font.Font(None, 26)
        self.mono_font = pygame.font.Font(None, 20)

    def draw_background(self):
        self.screen.fill(BG_COLOR)

    def draw_grid(self, origin_x, origin_y):
        """Рисует сетку и оси X/Y в рабочей области."""
        x0, y0 = GRID_AREA_X, GRID_AREA_Y
        x1 = x0 + GRID_AREA_WIDTH
        y1 = y0 + GRID_AREA_HEIGHT

        # Вертикальные линии
        for x in range(x0, x1 + 1, GRID_STEP):
            pygame.draw.line(self.screen, GRID_COLOR, (x, y0), (x, y1))
        # Горизонтальные линии
        for y in range(y0, y1 + 1, GRID_STEP):
            pygame.draw.line(self.screen, GRID_COLOR, (x0, y), (x1, y))

        # Оси X и Y 
        pygame.draw.line(self.screen, AXIS_COLOR, (x0, origin_y), (x1, origin_y), 2)
        pygame.draw.line(self.screen, AXIS_COLOR, (origin_x, y0), (origin_x, y1), 2)

        # Подписи осей
        x_label = self.small_font.render('X', True, AXIS_COLOR)
        y_label = self.small_font.render('Y', True, AXIS_COLOR)
        self.screen.blit(x_label, (x1 - 15, origin_y - 18))
        self.screen.blit(y_label, (origin_x + 8, y0 + 5))

    def draw_polygon(self, vertices_screen, color, width=0):
        """Рисует многоугольник по экранным координатам."""
        pts = [(int(round(p[0])), int(round(p[1]))) for p in vertices_screen]
        if len(pts) >= 3:
            pygame.draw.polygon(self.screen, color, pts, width)

    def draw_pivot(self, pivot_screen):
        x, y = int(round(pivot_screen[0])), int(round(pivot_screen[1]))
        pygame.draw.circle(self.screen, COLOR_PIVOT, (x, y), 6)
        pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 6, 2)

    def draw_panel(self, params, matrix_world, mode_name):
        x = PANEL_X
        y = PANEL_Y

        title = self.title_font.render('AFFINE TRANSFORM STUDIO', True, (30, 30, 30))
        self.screen.blit(title, (x, y))
        y += 30

        # Разделитель
        pygame.draw.line(self.screen, (180, 180, 180), (x, y), (x + PANEL_WIDTH - 20, y))
        y += 15

        param_lines = [
            f"Position: tx={params['tx']:.2f}, ty={params['ty']:.2f}",
            f"Rotation: {params['angle']:.2f}°",
            f"Scale: sx={params['sx']:.2f}, sy={params['sy']:.2f}",
            f"Shear: kx={params['shear_x']:.2f}, ky={params['shear_y']:.2f}",
            f"Reflect X: {'ON' if params['reflect_x'] else 'OFF'}",
            f"Reflect Y: {'ON' if params['reflect_y'] else 'OFF'}",
            f"Pivot: ({params['pivot_x']:.1f}, {params['pivot_y']:.1f})",
            f"Mode: {mode_name}",
            f"Selected: {'YES' if params['selected'] else 'NO'}",
        ]

        for line in param_lines:
            text = self.font.render(line, True, (30, 30, 30))
            self.screen.blit(text, (x, y))
            y += 22

        y += 10
        pygame.draw.line(self.screen, (180, 180, 180), (x, y), (x + PANEL_WIDTH - 20, y))
        y += 15

        # Матрица 3x3
        matrix_title = self.title_font.render('M_world', True, (30, 30, 30))
        self.screen.blit(matrix_title, (x, y))
        y += 25

        # Выводим результирующую матрицу построчно с фиксированной точностью.
        for row in range(3):
            row_text = '  '.join(f"{matrix_world[row, col]:8.3f}" for col in range(3))
            text = self.mono_font.render(f"[ {row_text} ]", True, (30, 30, 30))
            self.screen.blit(text, (x, y))
            y += 22

        y += 15
        pygame.draw.line(self.screen, (180, 180, 180), (x, y), (x + PANEL_WIDTH - 20, y))
        y += 15

        # Подсказки
        controls_title = self.title_font.render('CONTROLS', True, (30, 30, 30))
        self.screen.blit(controls_title, (x, y))
        y += 25

        controls = [
            'Arrows — Move',
            'Q/E — Rotate',
            'Z/X — Scale X',
            'A/D — Scale Y',
            'J/L — Shear X',
            'U/O — Shear Y',
            'H — Reflect X',
            'V — Reflect Y',
            'P+LMB — Set pivot',
            'LMB — Select object',
            'M — Switch mode',
            'R — Reset',
            'Esc — Exit',
        ]

        for line in controls:
            text = self.small_font.render(line, True, (70, 70, 70))
            self.screen.blit(text, (x, y))
            y += 18
