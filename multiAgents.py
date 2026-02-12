# multiAgents.py
# --------------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).


from util import manhattanDistance
from game import Directions
import random, util

from game import Agent
from pacman import GameState

class ReflexAgent(Agent):
    """
    A reflex agent chooses an action at each choice point by examining
    its alternatives via a state evaluation function.

    The code below is provided as a guide.  You are welcome to change
    it in any way you see fit, so long as you don't touch our method
    headers.
    """


    def getAction(self, gameState: GameState):
        """
        You do not need to change this method, but you're welcome to.

        getAction chooses among the best options according to the evaluation function.

        Just like in the previous project, getAction takes a GameState and returns
        some Directions.X for some X in the set {NORTH, SOUTH, WEST, EAST, STOP}
        """
        # Collect legal moves and successor states
        legalMoves = gameState.getLegalActions()

        # Choose one of the best actions
        scores = [self.evaluationFunction(gameState, action) for action in legalMoves]
        print("scores:",scores)
        bestScore = max(scores)
        print("best score:",bestScore)
        bestIndices = [index for index in range(len(scores)) if scores[index] == bestScore]
        #print("best indices:",bestIndices)
        chosenIndex = random.choice(bestIndices) # Pick randomly among the best

        "Add more of your code here if you want to"

        return legalMoves[chosenIndex]

    def evaluationFunction(self, currentGameState: GameState, action):
        """
        Design a better evaluation function here.

        The evaluation function takes in the current and proposed successor
        GameStates (pacman.py) and returns a number, where higher numbers are better.

        The code below extracts some useful information from the state, like the
        remaining food (newFood) and Pacman position after moving (newPos).
        newScaredTimes holds the number of moves that each ghost will remain
        scared because of Pacman having eaten a power pellet.

        Print out these variables to see what you're getting, then combine them
        to create a masterful evaluation function.
        """
        # Useful information you can extract from a GameState (pacman.py)
        successorGameState = currentGameState.generatePacmanSuccessor(action)
        newPos = successorGameState.getPacmanPosition()
        newFood = successorGameState.getFood()
        newGhostStates = successorGameState.getGhostStates()
        newScaredTimes = [ghostState.scaredTimer for ghostState in newGhostStates]


        manhattanDistances = [manhattanDistance(newPos, foodPos) for foodPos in newFood.asList()]
        distToClosestFood = min(manhattanDistances) if len(manhattanDistances) > 0 else 0
        foodWeight = 10.0
        foodGain= foodWeight*(1.0/(distToClosestFood)) if distToClosestFood > 0 else 0
        
        ghostWeight=0
        for ghost in newGhostStates:
            minDistToGhost = manhattanDistance(newPos, ghost.getPosition())
            if ghost.scaredTimer == 0 and minDistToGhost <= 2:
                return -99999
            else:
                ghostWeight+=(1.0/(minDistToGhost)) if minDistToGhost > 0 else 0


        "*** YOUR CODE HERE ***"
        return successorGameState.getScore()+foodGain-ghostWeight
def scoreEvaluationFunction(currentGameState: GameState):
    """
    This default evaluation function just returns the score of the state.
    The score is the same one displayed in the Pacman GUI.

    This evaluation function is meant for use with adversarial search agents
    (not reflex agents).
    """
    return currentGameState.getScore()

class MultiAgentSearchAgent(Agent):
    """
    This class provides some common elements to all of your
    multi-agent searchers.  Any methods defined here will be available
    to the MinimaxPacmanAgent, AlphaBetaPacmanAgent & ExpectimaxPacmanAgent.

    You *do not* need to make any changes here, but you can if you want to
    add functionality to all your adversarial search agents.  Please do not
    remove anything, however.

    Note: this is an abstract class: one that should not be instantiated.  It's
    only partially specified, and designed to be extended.  Agent (game.py)
    is another abstract class.
    """

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '2'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

class MinimaxAgent(MultiAgentSearchAgent):

    """
    Your minimax agent (question 2)
    """

    def minimax(self, gameState, depth, agentIndex):
        if depth == self.depth or gameState.isWin() or gameState.isLose():
            return self.evaluationFunction(gameState)
        
        if agentIndex==0:
            allActions = gameState.getLegalActions(agentIndex)
            UtilityPacman = float('-inf')
            for action in allActions:
                theSucessor = gameState.generateSuccessor(agentIndex, action)
                val = self.minimax(theSucessor, depth, 1)
                UtilityPacman = max(UtilityPacman, val)
            return UtilityPacman
        else:
            nextAIndex = (agentIndex + 1) % gameState.getNumAgents()
            nextDepth = depth
            if nextAIndex == 0:
                nextDepth += 1
            ghostAllActions = gameState.getLegalActions(agentIndex)
            UtilityGhost = float('inf')
            for ghostAction in ghostAllActions:
                ghostSuccessor = gameState.generateSuccessor(agentIndex, ghostAction)
                ghostVal = self.minimax(ghostSuccessor, nextDepth, nextAIndex)
                UtilityGhost = min(UtilityGhost, ghostVal)
            return UtilityGhost
        
    def getAction(self, gameState: GameState):
        """
        Returns the minimax action from the current gameState using self.depth
        and self.evaluationFunction.

        Here are some method calls that might be useful when implementing minimax.

        gameState.getLegalActions(agentIndex):
        Returns a list of legal actions for an agent
        agentIndex=0 means Pacman, ghosts are >= 1

        gameState.generateSuccessor(agentIndex, action):
        Returns the successor game state after an agent takes an action

        gameState.getNumAgents():
        Returns the total number of agents in the game

        gameState.isWin():
        Returns whether or not the game state is a winning state

        gameState.isLose():
        Returns whether or not the game state is a losing state
        """
        "*** YOUR CODE HERE ***"
        bestAction=None
        bestScore=float('-inf')
        CurrentGameStateActions = gameState.getLegalActions(self.index)
        for action in CurrentGameStateActions:
            successor=gameState.generateSuccessor(self.index, action)
            score = self.minimax(successor, 0, self.index+1)
            if score > bestScore:
                bestScore = score
                bestAction = action
        return bestAction
        
        util.raiseNotDefined()

class AlphaBetaAgent(MultiAgentSearchAgent):
    """
    Your minimax agent with alpha-beta pruning (question 3)
    """

    def minimax(self, gameState, depth, agentIndex, alpha, beta):
        if depth == self.depth or gameState.isWin() or gameState.isLose():
            return self.evaluationFunction(gameState)
        
        if agentIndex==0:
            allActions = gameState.getLegalActions(agentIndex)
            UtilityPacman = float('-inf')
            for action in allActions:
                theSucessor = gameState.generateSuccessor(agentIndex, action)
                val = self.minimax(theSucessor, depth, 1, alpha, beta)
                UtilityPacman = max(UtilityPacman, val)
                if UtilityPacman > beta:
                    return UtilityPacman
                alpha = max(alpha, UtilityPacman)
            return UtilityPacman
        else:
            nextAIndex = (agentIndex + 1) % gameState.getNumAgents()
            nextDepth = depth
            if nextAIndex == 0:
                nextDepth += 1
            ghostAllActions = gameState.getLegalActions(agentIndex)
            UtilityGhost = float('inf')
            for ghostAction in ghostAllActions:
                ghostSuccessor = gameState.generateSuccessor(agentIndex, ghostAction)
                ghostVal = self.minimax(ghostSuccessor, nextDepth, nextAIndex, alpha, beta)
                UtilityGhost = min(UtilityGhost, ghostVal)
                if UtilityGhost < alpha:
                    return UtilityGhost
                beta = min(beta, UtilityGhost)
            return UtilityGhost

    def getAction(self, gameState: GameState):
        """
        Returns the minimax action using self.depth and self.evaluationFunction
        """
        "*** YOUR CODE HERE ***"
        bestAction=None
        bestScore=float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        CurrentGameStateActions = gameState.getLegalActions(self.index)
        for action in CurrentGameStateActions:
            successor=gameState.generateSuccessor(self.index, action)
            score = self.minimax(successor, 0, self.index+1, alpha, beta)
            if score > bestScore:
                bestScore = score
                bestAction = action
            if bestScore > beta: 
                return bestAction
            alpha = max(alpha, bestScore)
        return bestAction
        util.raiseNotDefined()

class ExpectimaxAgent(MultiAgentSearchAgent):
    """
      Your expectimax agent (question 4)
    """

    def expectimax(self, gameState, depth, agentIndex):
        if depth == self.depth or gameState.isWin() or gameState.isLose():
            return self.evaluationFunction(gameState)
        
        if agentIndex==0:
            allActions = gameState.getLegalActions(agentIndex)
            UtilityPacman = float('-inf')
            for action in allActions:
                theSucessor = gameState.generateSuccessor(agentIndex, action)
                val = self.expectimax(theSucessor, depth, 1)
                UtilityPacman = max(UtilityPacman, val)
            return UtilityPacman
        else:
            nextAIndex = (agentIndex + 1) % gameState.getNumAgents()
            nextDepth = depth
            if nextAIndex == 0:
                nextDepth += 1
            ghostAllActions = gameState.getLegalActions(agentIndex)
            UtilityGhost = 0
            for ghostAction in ghostAllActions:
                ghostSuccessor = gameState.generateSuccessor(agentIndex, ghostAction)
                ghostVal = self.expectimax(ghostSuccessor, nextDepth, nextAIndex)
                UtilityGhost+= ghostVal
            UtilityGhost = UtilityGhost/len(ghostAllActions) if len(ghostAllActions) > 0 else 0 #simple change: taking average for uniform randomness instead of max. easy.
            return UtilityGhost
    

    def getAction(self, gameState: GameState):
        """
        Returns the expectimax action using self.depth and self.evaluationFunction

        All ghosts should be modeled as choosing uniformly at random from their
        legal moves.
        """
        "*** YOUR CODE HERE ***"
        bestAction=None
        bestScore=float('-inf')
        CurrentGameStateActions = gameState.getLegalActions(self.index)
        for action in CurrentGameStateActions:
            successor=gameState.generateSuccessor(self.index, action)
            score = self.expectimax(successor, 0, self.index+1)
            if score > bestScore:
                bestScore = score
                bestAction = action
        return bestAction
        util.raiseNotDefined()

def betterEvaluationFunction(currentGameState: GameState):
    """
    Your extreme ghost-hunting, pellet-nabbing, food-gobbling, unstoppable
    evaluation function (question 5).

    DESCRIPTION: <write something here so we know what you did>
    """
    "*** YOUR CODE HERE ***"
    newPos = currentGameState.getPacmanPosition()
    newFood = currentGameState.getFood()
    newGhostStates = currentGameState.getGhostStates()
    newScaredTimes = [ghostState.scaredTimer for ghostState in newGhostStates]


    manhattanDistances = [manhattanDistance(newPos, foodPos) for foodPos in newFood.asList()]
    distToClosestFood = min(manhattanDistances) if len(manhattanDistances) > 0 else 0
    foodWeight = 10.0
    foodGain= foodWeight*(1.0/(distToClosestFood)) if distToClosestFood > 0 else 0
    
    ghostWeight=0
    for ghost in newGhostStates:
        minDistToGhost = manhattanDistance(newPos, ghost.getPosition())
        if ghost.scaredTimer == 0 and minDistToGhost <= 2:
            return -99999
        elif ghost.scaredTimer > 0:
            ghostWeight-= 10.0*(1.0/(minDistToGhost)) if minDistToGhost > 0 else 0
        else:
            ghostWeight+=(1.0/(minDistToGhost)) if minDistToGhost > 0 else 0
            # ghostWeight+=0
    
    powerpelletBonus = 0
    powerPelletPositions = currentGameState.getCapsules()
    if powerPelletPositions:
        minDistToPowerPellet = min(manhattanDistance(newPos, pelletPos) for pelletPos in powerPelletPositions)
        powerpelletBonus = 5.0*(1.0/(minDistToPowerPellet)) if minDistToPowerPellet > 0 else 0


    "*** YOUR CODE HERE ***"
    return currentGameState.getScore()+foodGain-ghostWeight+powerpelletBonus
    util.raiseNotDefined()

# Abbreviation
better = betterEvaluationFunction
