import unittest

from snake import SnakeGame


class FixedRandom:
    def choice(self, values):
        return values[0]


class SnakeGameTests(unittest.TestCase):
    def make_game(self):
        return SnakeGame(width=8, height=8, rng=FixedRandom())

    def test_moves_forward_and_keeps_length(self):
        game = self.make_game()
        initial_length = len(game.snake)
        self.assertTrue(game.step())
        self.assertEqual(game.snake[0], (5, 4))
        self.assertEqual(len(game.snake), initial_length)

    def test_eating_food_grows_and_scores(self):
        game = self.make_game()
        game.food = (game.snake[0][0] + 1, game.snake[0][1])
        self.assertTrue(game.step())
        self.assertEqual(len(game.snake), 4)
        self.assertEqual(game.score, 1)
        self.assertNotIn(game.food, game.snake)

    def test_level_up_increases_speed_and_adds_obstacles(self):
        game = self.make_game()
        initial_speed = game.tick_interval
        game.score = game.FOOD_PER_LEVEL - 1
        game.food = (game.snake[0][0] + 1, game.snake[0][1])
        self.assertTrue(game.step())
        self.assertEqual(game.level, 2)
        self.assertLess(game.tick_interval, initial_speed)
        self.assertTrue(game.obstacles)

    def test_obstacle_collision_ends_game(self):
        game = self.make_game()
        target = (game.snake[0][0] + 1, game.snake[0][1])
        game.obstacles.add(target)
        self.assertFalse(game.step())
        self.assertTrue(game.game_over)
        self.assertIn("obstacle", game.game_over_reason)

    def test_reset_clears_level_progress_and_obstacles(self):
        game = self.make_game()
        game.level = 3
        game.score = 10
        game.obstacles.add((0, 0))
        game.reset()
        self.assertEqual(game.level, 1)
        self.assertEqual(game.score, 0)
        self.assertFalse(game.obstacles)

    def test_rejects_reverse_direction(self):
        game = self.make_game()
        self.assertFalse(game.turn("left"))
        self.assertEqual(game.direction, (1, 0))

    def test_wall_collision_ends_game(self):
        game = self.make_game()
        game.snake.clear()
        game.snake.extend([(7, 3), (6, 3), (5, 3)])
        game.direction = (1, 0)
        game.food = (0, 0)
        self.assertFalse(game.step())
        self.assertTrue(game.game_over)

    def test_game_over_stops_movement(self):
        game = self.make_game()
        game.game_over = True
        original_snake = list(game.snake)
        self.assertFalse(game.step())
        self.assertEqual(list(game.snake), original_snake)


if __name__ == "__main__":
    unittest.main()
