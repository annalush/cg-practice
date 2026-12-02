import numpy as np


def create_house():
    body = np.array([
        [-50.0, -30.0],
        [ 60.0, -30.0],
        [ 60.0,  50.0],
        [-50.0,  50.0],
    ], dtype=float)

    roof = np.array([
        [-65.0, -30.0],
        [  5.0, -80.0],
        [ 75.0, -30.0],
    ], dtype=float)

    door = np.array([
        [-10.0,  10.0],
        [ 20.0,  10.0],
        [ 20.0,  50.0],
        [-10.0,  50.0],
    ], dtype=float)

    window = np.array([
        [ 25.0, -20.0],
        [ 50.0, -20.0],
        [ 50.0,   0.0],
        [ 25.0,   0.0],
    ], dtype=float)

    return [
        {'name': 'body',   'vertices': body,   'color': (180, 140, 100)},
        {'name': 'roof',   'vertices': roof,   'color': (180,  80,  80)},
        {'name': 'door',   'vertices': door,   'color': (120,  70,  40)},
        {'name': 'window', 'vertices': window, 'color': (140, 200, 230)},
    ]
