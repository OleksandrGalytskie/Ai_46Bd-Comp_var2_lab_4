import os
import random

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

class GameObject:
    def __init__(self, x, y, width, height, symbol):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.symbol = symbol

    def get_occupied_cells(self, padding=0):
        """Повертає список координат, які займає об'єкт з урахуванням околу."""
        cells = []
        for i in range(self.x - padding, self.x + self.width + padding):
            for j in range(self.y - padding, self.y + self.height + padding):
                cells.append((i, j))
        return cells

class SpaceShip(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 1, 1, "A")

    def move_to(self, x, y):
        self.x = x
        self.y = y

class Obstacle(GameObject):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size, "#")

class Planet(GameObject):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size, "O")

class Game:
    def __init__(self, field_size=20):
        self.field_size = field_size
        self.obstacles = []
        self.ship = None
        self.planet = None
        self.game_over = False
        self.win = False
        self._setup_game()

    def _setup_game(self):
        # 1. Створюємо планету (4x4 або 5x5)
        p_size = random.randint(4, 5)
        px = random.randint(0, self.field_size - p_size)
        py = random.randint(0, self.field_size - p_size)
        self.planet = Planet(px, py, p_size)

        # 2. Створюємо перешкоди (до 4-ми)
        attempts = 0
        while len(self.obstacles) < 4 and attempts < 100:
            size = random.randint(1, 3)
            ox = random.randint(0, self.field_size - size)
            oy = random.randint(0, self.field_size - size)
            new_obs = Obstacle(ox, oy, size)
            
            # Перевірка відстані (мін 3 клітинки між перешкодами та планетою)
            if self._is_valid_placement(new_obs):
                self.obstacles.append(new_obs)
            attempts += 1

        # 3. Створюємо корабель (у вільному місці)
        while True:
            sx = random.randint(0, self.field_size - 1)
            sy = random.randint(0, self.field_size - 1)
            if (sx, sy) not in self.planet.get_occupied_cells(padding=2):
                self.ship = SpaceShip(sx, sy)
                break

    def _is_valid_placement(self, new_obj):
        # Перевірка відстані до планети
        p_cells = self.planet.get_occupied_cells(padding=3)
        if any(cell in p_cells for cell in new_obj.get_occupied_cells()):
            return False
        
        # Перевірка відстані до інших перешкод
        for obs in self.obstacles:
            obs_cells = obs.get_occupied_cells(padding=3)
            if any(cell in obs_cells for cell in new_obj.get_occupied_cells()):
                return False
        return True

    def draw_field(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        field = [["." for _ in range(self.field_size)] for _ in range(self.field_size)]

        # Малюємо планету
        for x, y in self.planet.get_occupied_cells():
            if 0 <= x < self.field_size and 0 <= y < self.field_size:
                field[y][x] = self.planet.symbol

        # Малюємо перешкоди
        for obs in self.obstacles:
            for x, y in obs.get_occupied_cells():
                if 0 <= x < self.field_size and 0 <= y < self.field_size:
                    field[y][x] = obs.symbol

        # Малюємо корабель
        field[self.ship.y][self.ship.x] = self.ship.symbol

        print("   " + "".join([f"{i:2}" for i in range(self.field_size)]))
        for idx, row in enumerate(field):
            print(f"{idx:2} " + " ".join(row))

    def check_collision(self, start_x, start_y, end_x, end_y):
        """Перевіряє лінійний шлях на перетин з перешкодами + їх окіл."""
        # Проста реалізація дискретної перевірки шляху
        steps = max(abs(end_x - start_x), abs(end_y - start_y)) * 2
        for i in range(steps + 1):
            t = i / steps if steps > 0 else 1
            curr_x = int(round(start_x + t * (end_x - start_x)))
            curr_y = int(round(start_y + t * (end_y - start_y)))
            
            # Перевірка зіткнення з перешкодами (окіл 1)
            for obs in self.obstacles:
                if (curr_x, curr_y) in obs.get_occupied_cells(padding=1):
                    return "CRASH"
            
            # Перевірка входу в атмосферу планети (окіл 1)
            if (curr_x, curr_y) in self.planet.get_occupied_cells(padding=1):
                return "WIN"
        
        return "MOVE"

    def run(self):
        while not self.game_over:
            self.draw_field()
            print(f"\nПоточна позиція корабля: ({self.ship.x}, {self.ship.y})")
            try:
                target_x = int(input("Введіть X наступної точки: "))
                target_y = int(input("Введіть Y наступної точки: "))
                
                if not (0 <= target_x < self.field_size and 0 <= target_y < self.field_size):
                    print("Координати за межами поля!")
                    continue

                status = self.check_collision(self.ship.x, self.ship.y, target_x, target_y)
                
                if status == "CRASH":
                    self.ship.move_to(target_x, target_y)
                    self.draw_field()
                    print("\nКАТАСТРОФА! Ви врізалися в перешкоду або її окіл!")
                    self.game_over = True
                elif status == "WIN":
                    self.ship.move_to(target_x, target_y)
                    self.draw_field()
                    print("\nПЕРЕМОГА! Корабель успішно увійшов в атмосферу планети.")
                    self.game_over = True
                else:
                    self.ship.move_to(target_x, target_y)
            except ValueError:
                print("Будь ласка, вводьте тільки цілі числа.")

if __name__ == "__main__":
    game = Game(field_size=20)
    game.run()