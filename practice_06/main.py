import pygame
from geometry import MODELS
from renderer import Renderer
from settings import WIDTH, HEIGHT, FPS, MIN_RADIUS, MAX_RADIUS

class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Просмотр 3D-геометрии — практическая работа №6')
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.running = True
        self.dragging = False
        self.reset()

    def reset(self):
        """Возвращает модель и камеру к исходным параметрам."""
        # Начальные настройки модели и орбитальной камеры.
        self.name, self.mode = 'Cube', 'Perspective'
        self.yaw, self.pitch, self.radius, self.angle = 35.0, 25.0, 7.0, 0.0
        self.dragging = False

    def handle_events(self):
        """Обрабатывает события окна, клавиатуры и мыши."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: self.running = False
                elif event.key == pygame.K_1: self.name = 'Cube'
                elif event.key == pygame.K_2: self.name = 'Pyramid'
                elif event.key == pygame.K_p: self.mode = 'Orthographic' if self.mode == 'Perspective' else 'Perspective'
                elif event.key == pygame.K_r: self.reset()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Движение мыши влияет на камеру только во время перетаскивания.
                self.dragging = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging = False
            elif event.type == pygame.MOUSEMOTION and self.dragging:
                # Ограничение pitch не позволяет камере совпасть с вертикальной осью.
                self.yaw = (self.yaw + event.rel[0] * 0.4) % 360
                self.pitch = max(-80.0, min(80.0, self.pitch + event.rel[1] * 0.4))
            elif event.type == pygame.MOUSEWHEEL:
                # Ограничиваем радиус, чтобы камера не приближалась слишком близко.
                self.radius = max(MIN_RADIUS, min(MAX_RADIUS, self.radius - event.y * 0.5))

    def update(self, dt):
        """Обновляет угол модели с учётом времени с предыдущего кадра."""
        keys = pygame.key.get_pressed()
        self.angle = (self.angle + (keys[pygame.K_d] - keys[pygame.K_a]) * 75 * dt) % 360

    def run(self):
        """Запускает основной цикл обработки событий и отрисовки."""
        try:
            while self.running:
                # Ограничиваем большой скачок времени после задержки окна.
                dt = min(self.clock.tick(FPS) / 1000.0, 0.1)
                self.handle_events()
                self.update(dt)
                self.renderer.draw(MODELS[self.name], self.name, self.mode, self.yaw, self.pitch, self.radius, self.angle, self.clock.get_fps())
        finally:
            pygame.quit()

if __name__ == '__main__':
    App().run()
