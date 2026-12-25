"""Polygon TESTAMENT fantasy points for ONE player in ONE innings."""

CATEGORIES = {"WK", "BAT", "AR", "BOWL"}


def batting_points(category, runs, fours, sixes, dismissed):
    if category not in CATEGORIES:
        raise ValueError(f"Unknown category: {category}")
    if 4 * fours + 6 * sixes > runs:
        raise ValueError("Boundary runs cannot exceed total runs")

    points = runs + 4 * fours + 6 * sixes

    # Highest milestone only, so check from the top and stop at the first hit
    for threshold, bonus in [(150, 24), (125, 20), (100, 16),
                             (75, 12), (50, 8), (25, 4)]:
        if runs >= threshold:
            points += bonus
            break

    if runs == 0 and dismissed and category != "BOWL":
        points -= 4

    return points


def bowling_points(wickets, bowled_lbw_hitwicket):
    if bowled_lbw_hitwicket > wickets:
        raise ValueError("Bowled/LBW/hit-wicket count cannot exceed wickets")

    points = 20 * wickets + 8 * bowled_lbw_hitwicket

    for threshold, bonus in [(6, 12), (5, 8), (4, 4)]:
        if wickets >= threshold:
            points += bonus
            break

    return points


def fielding_points(catches=0, stumpings=0, direct_runouts=0, assisted_throws=0):
    return 8 * catches + 12 * stumpings + 12 * direct_runouts + 6 * assisted_throws
