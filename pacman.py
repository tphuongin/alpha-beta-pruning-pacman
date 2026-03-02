class Pacman:
    def __init__(self, start_pos):
        self.position = start_pos

    def move(self, action):
        self.position = (
            self.position[0] + action[0],
            self.position[1] + action[1]
        )