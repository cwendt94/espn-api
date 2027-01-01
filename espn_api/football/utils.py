# Helper functions for json parsing and power rankings

from typing import Any, List, Sequence, Tuple


def json_parsing(obj: Any, key: str) -> Any:
    """Recursively pull values of specified key from nested JSON."""
    arr: List[Any] = []

    def extract(obj: Any, arr: List[Any], key: str) -> List[Any]:
        """Return all matching values in an object."""
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, (dict)) or (
                    isinstance(v, (list)) and v and isinstance(v[0], (list, dict))
                ):
                    extract(v, arr, key)
                elif k == key:
                    arr.append(v)
        elif isinstance(obj, list):
            for item in obj:
                extract(item, arr, key)
        return arr

    results = extract(obj, arr, key)
    return results[0] if results else results


def square_matrix(X: Sequence[Sequence[float]]) -> List[List[float]]:
    """Squares a matrix"""
    result = [[0.0 for x in range(len(X))] for y in range(len(X))]

    # iterate through rows of X
    for i in range(len(X)):

        # iterate through columns of X
        for j in range(len(X)):

            # iterate through rows of X
            for k in range(len(X)):
                result[i][j] += X[i][k] * X[k][j]

    return result


def add_matrix(
    X: Sequence[Sequence[float]], Y: Sequence[Sequence[float]]
) -> List[List[float]]:
    """Adds two matrices"""
    result = [[0.0 for x in range(len(X))] for y in range(len(X))]

    for i in range(len(X)):

        # iterate through columns
        for j in range(len(X)):
            result[i][j] = X[i][j] + Y[i][j]

    return result


def two_step_dominance(X: Sequence[Sequence[float]]) -> List[float]:
    """Returns result of two step dominance formula"""
    matrix = add_matrix(square_matrix(X), X)
    result = [sum(x) for x in matrix]
    return result


def power_points(
    dominance: Sequence[float], teams: Sequence[Any], week: int
) -> List[Tuple[str, Any]]:
    """Returns list of power points"""
    if week <= 0:
        week = 1
    power_points = []
    for i, team in zip(dominance, teams):
        avg_score = sum(team.scores[:week]) / week
        avg_mov = sum(team.mov[:week]) / week

        power = "{0:.2f}".format(
            (int(i) * 0.8) + (int(avg_score) * 0.15) + (int(avg_mov) * 0.05)
        )
        power_points.append(power)
    power_tup = [(i, j) for (i, j) in zip(power_points, teams)]
    return sorted(power_tup, key=lambda tup: float(tup[0]), reverse=True)
