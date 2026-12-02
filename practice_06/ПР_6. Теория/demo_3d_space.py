import numpy as np

WIDTH, HEIGHT = 960, 640
CX, CY = WIDTH // 2, HEIGHT // 2 + 35
FOCAL = 700.0  # фокусный коэффициент в пикселях

# Камера не стоит в начале координат: поэтому все три оси хорошо видны.
EYE = np.array([6.0, 5.0, 8.0])
TARGET = np.array([0.0, 0.0, 0.0])
WORLD_UP = np.array([0.0, 1.0, 0.0])

# Три направления камеры: куда смотрим, вправо, вверх.
FORWARD = TARGET - EYE
FORWARD = FORWARD / np.linalg.norm(FORWARD)
RIGHT = np.cross(FORWARD, WORLD_UP)
RIGHT = RIGHT / np.linalg.norm(RIGHT)
UP = np.cross(RIGHT, FORWARD)


def project(point):
    """Перевести мировую 3D-точку в экранные (u, v) или вернуть None."""
    relative = np.asarray(point, dtype=float) - EYE
    depth = float(relative @ FORWARD)
    if depth <= 0.2:
        return None  # точка за камерой или слишком близко

    x_cam = float(relative @ RIGHT)
    y_cam = float(relative @ UP)
    u = CX + FOCAL * x_cam / depth
    v = CY - FOCAL * y_cam / depth  # экранная Y направлена вниз
    return (int(round(u)), int(round(v)))


def main():
    import pygame

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("First 3D space: axes and grid")
    font = pygame.font.Font(None, 25)
    clock = pygame.time.Clock()

    def line3d(a, b, color, thickness=2):
        """Для PyGame 3D-отрезок — обычная 2D-линия после проекции."""
        p1, p2 = project(a), project(b)
        if p1 is not None and p2 is not None:
            pygame.draw.line(screen, color, p1, p2, thickness)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        screen.fill((19, 27, 40))

        # Плоскость земли: y=0, линии вдоль X и Z.
        for t in range(-3, 4):
            line3d((-3, 0, t), (3, 0, t), (58, 72, 92))
            line3d((t, 0, -3), (t, 0, 3), (58, 72, 92))

        # Оси начинаются в одной мировой точке (0,0,0).
        axes = [
            ((3, 0, 0), (239, 101, 103), "X"),
            ((0, 3, 0), (111, 221, 161), "Y"),
            ((0, 0, 3), (96, 174, 242), "Z"),
        ]
        for end, color, label in axes:
            line3d((0, 0, 0), end, color, 4)
            pos = project(end)
            if pos is not None:
                screen.blit(font.render(label, True, color), (pos[0] + 7, pos[1] - 10))

        # Одна точка над плоскостью земли.
        p = project((1, 1, 1))
        if p is not None:
            pygame.draw.circle(screen, (244, 203, 107), p, 7)
            screen.blit(font.render("P = (1, 1, 1)", True, (244, 203, 107)),
                        (p[0] + 12, p[1] - 28))

        screen.blit(font.render("3D points -> camera -> projection -> PyGame pixels",
                                True, (223, 229, 239)), (24, 20))
        screen.blit(font.render("ESC - exit; change EYE in the code to change view",
                                True, (172, 188, 209)), (24, HEIGHT - 35))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
