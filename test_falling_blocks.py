from falling_blocks import HEIGHT, SIZE, WIDTH, Game, autopilot


def test_speed_rises_every_20_points_and_stops_at_30() -> None:
    game = Game()
    speeds = []
    for score in (0, 19, 20, 199, 200, 5000):
        game.score = score
        speeds.append(game.speed)
    assert speeds == [10, 10, 12, 28, 30, 30]


def test_player_stays_on_the_screen() -> None:
    game = Game()
    for direction in ("left", "right", "up", "down"):
        for _ in range(100):
            game.move(direction)
        assert 0 <= game.x <= WIDTH - SIZE and 0 <= game.y <= HEIGHT - SIZE


def test_touching_edges_is_not_a_hit_but_an_overlap_is() -> None:
    game = Game()
    game.blocks = [[game.x + SIZE, game.y], [game.x, game.y - SIZE]]
    assert not game.hits(game.x, game.y)
    game.blocks = [[game.x + SIZE - 1, game.y]]
    assert game.hits(game.x, game.y)


def test_every_block_that_leaves_the_screen_scores_once() -> None:
    game = Game(seed=1)
    game.blocks = [[0, HEIGHT - 1], [100, HEIGHT - 1], [200, 0]]
    game.step()
    assert game.score == 2


def test_autopilot_beats_standing_still() -> None:
    def score(player, seed: int) -> int:  # type: ignore[no-untyped-def]
        game = Game(seed)
        for _ in range(3000):
            game.move(player(game))
            game.step()
            if game.over:
                break
        return game.score

    seeds = range(10)
    assert sum(score(autopilot, s) for s in seeds) > 5 * sum(score(lambda _: "stay", s) for s in seeds)
