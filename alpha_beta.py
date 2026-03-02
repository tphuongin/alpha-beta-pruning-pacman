from settings import SEARCH_DEPTH
from utils import manhattan

def evaluation(state):
    if state.isLose():
        return 9999  # Good for ghosts (caught Pacman)
    if state.isWin():
        return -9999  # Bad for ghosts (Pacman ate all food)

    pac = state.pacman.position
    
    ghost_bonus = 0
    for ghost in state.ghosts:
        ghost_dist = manhattan(pac, ghost.position)
        # Gần pacman
        ghost_bonus += 30 / (ghost_dist + 1)
    
    
    food_penalty = -state.score  #pacman ăn càng nhiều thì càng bị trừ điểm
    
    # Food distance 
    food_dist = min([manhattan(pac, f) for f in state.food]) if state.food else 0
    food_move_penalty = -3 / (food_dist + 1)
    
    return ghost_bonus + food_penalty + food_move_penalty


def alpha_beta(state, depth, alpha, beta, agent, ghost_idx=0):

    if depth == 0 or state.isWin() or state.isLose():
        return evaluation(state)

    if agent == 0:  # MIN (Pacman)
        value = float("inf")
        for action in state.getLegalActions(0):
            value = min(value,
                alpha_beta(state.generateSuccessor(0, action),
                           depth, alpha, beta, 1, ghost_idx))
            beta = min(beta, value)
            if beta <= alpha:
                break
        return value

    else:  # MAX (Ghost)
        value = -float("inf")
        legal_actions = state.getLegalActions(agent)
        
        if not legal_actions:
            next_agent = agent + 1
            if next_agent > len(state.ghosts):
                next_agent = 0
                next_depth = depth - 1
            else:
                next_depth = depth
            return alpha_beta(state, next_depth, alpha, beta, next_agent, ghost_idx)
        
        for action in legal_actions:
            next_agent = agent + 1
            if next_agent > len(state.ghosts):  # quay lại lượt pacman
                next_agent = 0
                next_depth = depth - 1
            else:
                next_depth = depth
            
            value = max(value,
                alpha_beta(state.generateSuccessor(agent, action),
                           next_depth, alpha, beta, next_agent, ghost_idx))
            alpha = max(alpha, value)
            if beta <= alpha:
                break
        return value


def get_best_action(state, agent=None):
    
    if agent is not None and agent != 0:
        ghost_idx = agent - 1
        legal_actions = state.getLegalActions(agent)
        
        if not legal_actions:
            return None
        
        best_score = -float("inf")
        best_action = legal_actions[0]
        
        for action in legal_actions:
            # After ghost moves, check next agent
            next_agent = agent + 1
            if next_agent > len(state.ghosts):
                next_agent = 0
                next_depth = SEARCH_DEPTH - 1
            else:
                next_depth = SEARCH_DEPTH
            
            score = alpha_beta(
                state.generateSuccessor(agent, action),
                next_depth,  
                -float("inf"),
                float("inf"),
                next_agent,
                ghost_idx
            )
            
            if score > best_score:
                best_score = score
                best_action = action
        
        return best_action