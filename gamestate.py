from copy import deepcopy
from utils import manhattan

class GameState:
    def __init__(self, pacman, ghosts, food, walls, score=0, level=1):
        self.pacman = pacman
        self.ghosts = ghosts 
        self.food = food
        self.walls = walls
        self.score = score
        self.level = level
        self.ate_food = False
        self.ate_ghost = False

    def isWin(self):
        return len(self.food) == 0

    def isLose(self):
        for ghost in self.ghosts:
            if self.pacman.position == ghost.position:
                return True
        return False

    def getLegalActions(self, agent):
        directions = [(0,1),(0,-1),(1,0),(-1,0)]
        
        if agent == 0:  # Pacman
            pos = self.pacman.position
        else:  # Ghost
            ghost_idx = agent - 1
            if ghost_idx >= len(self.ghosts):
                return []
            pos = self.ghosts[ghost_idx].position

        actions = []
        for d in directions:
            new = (pos[0]+d[0], pos[1]+d[1])
            if new not in self.walls:
                actions.append(d)

        return actions

    def generateSuccessor(self, agent, action):
        new_state = deepcopy(self)
        new_state.ate_food = False
        new_state.ate_ghost = False

        if agent == 0:  # Pacman
            new_state.pacman.move(action)
            
            # Check if ate food
            if new_state.pacman.position in new_state.food:
                new_state.food.remove(new_state.pacman.position)
                new_state.score += 10
                new_state.ate_food = True
        
        else:  # Ghost
            ghost_idx = agent - 1
            if ghost_idx < len(new_state.ghosts):
                new_state.ghosts[ghost_idx].move(action)

        return new_state
