from classes.plants import Plant


class PlantLayer:

    def __init__(self):
        self.width = 21
        self.height = 21
        self.layerStart = 3
        self.layerEnd = 18
        self.scale = 2
        self.dataLayer = self.generateRandomFruitLayer()

    def generateFruitHeadLayer(self) -> list[list[int]]:
        cropsHead = [[0 for _ in range(self.width)] for _ in range(self.height)]
        for x in range(self.layerStart, self.layerEnd):
            for y in range(self.layerStart, self.layerEnd):
                if self.hasPlant(x, y):
                    if self.getPlant(x, y).hasUpperLayer():
                        cropsHead[x - 1][y] = self.getPlant(x, y).getUpperLayer()
        return cropsHead

    def generateWetLayer(self) -> list[list[int]]:
        wet_patch = [[0 for _ in range(self.width)] for _ in range(self.height)]
        for x in range(self.layerStart, self.layerEnd):
            for y in range(self.layerStart, self.layerEnd):
                if self.isWatered(x, y):
                    wet_patch[x][y] = 69
        return wet_patch

    def generateFruitTextureLayer(self) -> list[list[int]]:
        crops = [[0 for _ in range(self.width)] for _ in range(self.height)]
        for x in range(self.layerStart, self.layerEnd):
            for y in range(self.layerStart, self.layerEnd):
                if self.hasPlant(x, y):
                    crops[x][y] = self.getPlant(x, y).getTexture()
        return crops

    def getPlant(self, x, y) -> Plant | None:
        if not self.hasPlant(x, y):
            return None
        return self.dataLayer[x][y]

    def hasPlant(self, x, y) -> bool:
        if self.dataLayer[x][y]:
            return True
        return False

    def deletePlant(self, x, y) -> None:
        self.dataLayer[x][y] = None

    def isWatered(self, x, y) -> bool:
        if not self.hasPlant(x, y):
            return False
        return self.dataLayer[x][y].isWatered()

    def generateRandomFruitLayer(self) -> list[list[Plant]]:
        # Generates Random Fruit Layer
        width, height, layerStart, layerEnd = 21, 21, 3, 18
        return [[Plant.randomPlant(x, y, layerStart, layerEnd) for x in range(width)] for y in range(height)]

    def generateLayers(self) -> list[list[list[int]]]:
        layers = [self.generateWetLayer(), self.generateFruitTextureLayer(), self.generateFruitHeadLayer()]
        return layers
