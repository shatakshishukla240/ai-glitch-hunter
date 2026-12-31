from glitch_hunter.loader import load_csv
from glitch_hunter.simulator import generate_normal


def test_output_passes_loader(tmp_path):
    path = tmp_path / "normal.csv"
    generate_normal(600).to_csv(path, index=False)
    assert len(load_csv(path)) == 600


def test_same_seed_gives_same_data():
    assert generate_normal(600, seed=1).equals(generate_normal(600, seed=1))


def test_different_seed_gives_different_data():
    assert not generate_normal(600, seed=1).equals(generate_normal(600, seed=2))


def test_normal_data_is_healthy():
    df = generate_normal(3600)
    assert df["incident"].sum() == 0
    assert df["speed"].between(1.4, 1.6).all()


def test_signals_are_related():
    df = generate_normal(3600)
    assert df["temperature"].corr(df["current"]) > 0.5