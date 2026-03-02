class Ghost:
    def __init__(self, start_pos, name="Blinky", color=(255, 0, 0)):
        self.position = start_pos
        self.name = name
        self.color = color

    def move(self, action):
        self.position = (
            self.position[0] + action[0],
            self.position[1] + action[1]
        )
    
    