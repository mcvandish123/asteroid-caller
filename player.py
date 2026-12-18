from constants import PLAYER_RADIUS
from circleshape import CircleShape
import pygame

class Player(CircleShape):
    def __init__(self, x: int, y: int):
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0.0
