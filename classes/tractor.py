import random
import heapq

import pygame

from classes import decisionTree


class Tractor:

    def __init__(self, plantLayer, velocity=1, fuel=100, water=100, thresholds=None):
        self.x = random.randint(0, plantLayer.width)
        self.y = random.randint(0, plantLayer.height)
        self.velocity = velocity
        self.fuel = fuel
        self.water = water
        self.direction = "up"
        self.path = []
        self.plantLayer = plantLayer

        self.decisionTree = None
        self.currentTask = None
        self.currentTarget = None
        self.thresholds = thresholds if thresholds else self.get_default_thresholds()

        tractor_img = pygame.transform.scale(pygame.image.load("assets/tractor_front1.png"),
                                             (16 * self.plantLayer.scale, 16 * self.plantLayer.scale))
        self.tractor_imgs = {
            "up": tractor_img,
            "right": pygame.transform.rotate(tractor_img, -90),
            "down": pygame.transform.rotate(tractor_img, 180),
            "left": pygame.transform.rotate(tractor_img, 90)
        }

    def tick(self):
        if not self.path:
            path = self.findPath()
            if path:
                self.setPath(path[1:])

        self.step()

    def generateRenderLayer(self):
        tractor_layer = [[0 for _ in range(self.plantLayer.width)] for _ in range(self.plantLayer.height)]
        tractor_layer[self.x][self.y] = self.tractor_imgs[self.direction]
        print(tractor_layer)
        return tractor_layer

    def renderOnScreen(self, screen):
        renderX = self.x * 16 * self.plantLayer.scale
        renderY = self.y * 16 * self.plantLayer.scale
        screen.blit(self.tractor_imgs[self.direction], (renderX, renderY))

    def get_default_thresholds(self):
        return {
            "fuel_low": 45, "fuel_medium": 102, "water_low": 44, "water_medium": 43,
            "plants_many": 77, "plant_dist_far": 11, "plant_dist_medium": 1,
            "dry_plant_dist_far": 1, "dry_plant_dist_medium": 8,
            "base_dist_far": 23, "base_dist_medium": 16
        }

    def teachModel(self, examples, attributes, defaultClass, classAttribute='class'):
        self.decisionTree = decisionTree.treelearn(examples, attributes, defaultClass, classAttribute)
        myTree = self.decisionTree
        with open("drzewo.txt", "w", encoding="utf-8") as f:
            def printTreeToFile(tree, indent=""):
                if tree.isLeaf():
                    f.write(f"{indent}=> {tree.decision}\n")
                else:
                    for val, branch in tree.branches.items():
                        f.write(f"{indent}{tree.attr} = {val}\n")
                        printTreeToFile(branch, indent + "  ")

            printTreeToFile(myTree)

    def findClosestDryPlant(self):

        target = (0, 0)
        leastDistance = float('inf')

        for x in range(self.plantLayer.width):
            for y in range(self.plantLayer.height):
                if self.plantLayer.hasPlant(y, x):
                    plant = self.plantLayer.getPlant(y, x)
                    if plant.needsWater():
                        dist = self.dist((self.x, self.y), (x, y))
                        if dist < leastDistance:
                            leastDistance = dist
                            target = (x, y)
        return target, leastDistance

    def findClosestMaturePlant(self):

        target = (0, 0)
        leastDistance = float('inf')

        for x in range(self.plantLayer.width):
            for y in range(self.plantLayer.height):
                if self.plantLayer.hasPlant(y, x):
                    plant = self.plantLayer.getPlant(y, x)
                    if plant.isMature():
                        dist = self.dist((self.x, self.y), (x, y))
                        if dist < leastDistance:
                            leastDistance = dist
                            target = (x, y)
        return target, leastDistance

    def countPlants(self):
        dry, mature = 0, 0

        for x in range(self.plantLayer.width):
            for y in range(self.plantLayer.height):
                if self.plantLayer.hasPlant(y, x):
                    plant = self.plantLayer.getPlant(y, x)
                    if plant.isMature():
                        mature += 1
                    if plant.needsWater():
                        dry += 1
        return dry, mature

    def getState(self):
        fuelState = 'wysoki'
        if self.fuel < self.thresholds['fuel_low']:
            fuelState = 'niski'
        elif self.fuel < self.thresholds['fuel_medium']:
            fuelState = 'sredni'

        waterState = 'wysoki'
        if self.water < self.thresholds['water_low']:
            waterState = 'niski'
        elif self.water < self.thresholds['water_medium']:
            waterState = 'sredni'

        dryPlants, maturePlants = self.countPlants()
        plantsWaterState = 'brak'
        if dryPlants > self.thresholds['plants_many']:
            plantsWaterState = 'duzo'
        elif dryPlants > 0:
            plantsWaterState = 'kilka'

        plantsCollectState = 'brak'
        if maturePlants > self.thresholds['plants_many']:
            plantsCollectState = 'duzo'
        elif maturePlants > 0:
            plantsCollectState = 'kilka'

        _, plantDistance = self.findClosestMaturePlant()
        closestPlant = 'blisko'
        if plantDistance > self.thresholds['plant_dist_far']:
            closestPlant = 'daleko'
        elif plantDistance > self.thresholds['plant_dist_medium']:
            closestPlant = 'srednio'

        _, dryPlantDistance = self.findClosestDryPlant()
        closestDryPlant = 'blisko'
        if dryPlantDistance > self.thresholds['dry_plant_dist_far']:
            closestDryPlant = 'daleko'
        elif dryPlantDistance > self.thresholds['dry_plant_dist_medium']:
            closestDryPlant = 'srednio'

        baseDistance = self.dist(self.getPosition(), (1, 1))
        baseDistanceState = 'blisko'
        if baseDistance > self.thresholds['base_dist_far']:
            baseDistanceState = 'daleko'
        elif baseDistance > self.thresholds['base_dist_medium']:
            baseDistanceState = 'daleko'

        return {
            "paliwo": fuelState,
            "woda": waterState,
            "roslinyDoPodlania": plantsWaterState,
            "roslinyDoZbioru": plantsCollectState,
            "odlegloscOdRosliny": closestPlant,
            "odlegloscOdSuchejRosliny": closestDryPlant,
            "odlegloscOdBazy": baseDistanceState
        }

    def decide(self):
        state = self.getState()
        decision = decisionTree.decision(self.decisionTree, state)
        if decision is not None:
            return decision
        return 'explore'

    def findTarget(self, task):
        if task == 'refuel':
            return (1, 1)
        elif task == 'rewater':
            return (1, 2)
        elif task == 'waterPlant':
            target, _ = self.findClosestDryPlant()
            return target
        elif task == 'collectPlant':
            target, _ = self.findClosestMaturePlant()
            return target
        elif task == 'explore':
            return (random.randint(self.plantLayer.layerStart, self.plantLayer.layerEnd),
                    random.randint(self.plantLayer.layerStart, self.plantLayer.layerEnd))
        return (random.randint(self.plantLayer.layerStart, self.plantLayer.layerEnd),
                random.randint(self.plantLayer.layerStart, self.plantLayer.layerEnd))

    def updateGoal(self):
        task = self.decide()
        target = self.findTarget(task)
        self.currentTask = task
        self.currentTarget = target

    def action(self):
        if self.currentTarget is None:
            return
        if (self.x, self.y) != self.currentTarget:
            return
        actionSuccess = False
        if self.currentTask == 'waterPlant':
            plant = self.plantLayer.getPlant(self.y, self.x)
            if plant.needsWater():
                plant.water()
                self.water -= 10
                actionSuccess = True
        elif self.currentTask == 'collectPlant':
            plant = self.plantLayer.getPlant(self.y, self.x)
            if plant.isMature():
                actionSuccess = True
                self.plantLayer.deletePlant(self.y, self.x)
        elif self.currentTask == 'refuel':
            self.refill_fuel()
            actionSuccess = True
        elif self.currentTask == 'rewater':
            self.refill_water()
            actionSuccess = True
        elif self.currentTask == 'explore':
            actionSuccess = True

        if actionSuccess:
            self.currentTask = None
            self.currentTarget = None
            self.path = None

    def step(self):
        if not self.path:
            if self.currentTarget is None or (self.x, self.y) == self.currentTarget:
                if self.currentTarget is not None and (self.x, self.y) == self.currentTarget:
                    self.action()

                if self.currentTarget is None:
                    self.updateGoal()

            if self.currentTarget is None:
                return

            path = self.findPath()
            if path:
                if len(path) > 1:
                    self.setPath(path[1:])
                else:
                    self.setPath(path)
            else:
                self.currentTarget = None
                self.currentTask = None
            return

        nextX, nextY, nextDir = self.path[0]
        if self.direction != nextDir:
            self.direction = nextDir
            return

        if self.fuel <= 0:
            self.path = []
            self.currentTask = 'refuel'
            self.currentTarget = self.findTarget('refuel')
            return

        self.x = nextX
        self.y = nextY
        self.fuel -= 1
        self.path.pop(0)

    def findGoal(self):
        if self.currentTarget is None:
            self.updateGoal()
            if self.currentTarget is None:
                return self.randomGoal
        return self.currentTarget

    def setPath(self, path):
        self.path = path

    def dist(self, current, target):
        return abs(current[0] - target[0]) + abs(current[1] - target[1])

    def findPath(self):
        startState = (self.x, self.y, self.direction)
        goal = self.findGoal()
        if goal is None:
            return []

        def tileCost(tileX, y):
            if not (0 <= y < self.plantLayer.height and 0 <= tileX < self.plantLayer.width):
                return float('inf')
            if self.plantLayer.hasPlant(y, tileX):
                tile = self.plantLayer.getPlant(y, tileX)
                return {0: 1, 1: 2, 2: 3, 3: 4}.get(tile.getGrowthStage(), 1)
            return 1

        def turnLeft(d):
            return {"up": "left", "left": "down", "down": "right", "right": "up"}[d]

        def turnRight(d):
            return {"up": "right", "right": "down", "down": "left", "left": "up"}[d]

        def moveForward(tileX, y, d):
            delta = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[d]
            return tileX + delta[0], y + delta[1]

        openSet = []
        score = self.dist((startState[0], startState[1]), goal)
        heapq.heappush(openSet, (score, startState))

        cameFrom = {}
        gScore = {startState: 0}
        while openSet:
            currentDistVal, currentState = heapq.heappop(openSet)
            cx, cy, cdir = currentState
            if (cx, cy) == goal:
                return self.reconstructPath(cameFrom, currentState)

            possMoves = []
            turnCost = tileCost(cx, cy)
            turnLeftState = (cx, cy, turnLeft(cdir))
            possMoves.append((turnLeftState, turnCost))

            turnRightState = (cx, cy, turnRight(cdir))
            possMoves.append((turnRightState, turnCost))

            nx, ny = moveForward(cx, cy, cdir)
            if 0 <= nx < 21 and 0 <= ny < 21:
                forwardCost = tileCost(nx, ny)
                forwardState = (nx, ny, cdir)
                possMoves.append((forwardState, forwardCost))

            for neighborState, cost in possMoves:
                x = gScore[currentState] + cost
                if neighborState not in gScore or x < gScore[neighborState]:
                    cameFrom[neighborState] = currentState
                    gScore[neighborState] = x
                    val = x + self.dist((neighborState[0], neighborState[1]), goal)
                    heapq.heappush(openSet, (val, neighborState))
        return []

    def reconstructPath(self, came_from, current):
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path

    def getPosition(self):
        return (self.x, self.y)

    def refill_fuel(self):
        self.fuel = 100

    def refill_water(self):
        self.water = 100
