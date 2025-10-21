import random
import time


class Plant:
    SPECIES_GROWTH_TIME = {
        "kalafior": [5, 10],
        "melon": [6, 12],
        "kapusta": [10, 20],
        "owocQi": [30, 40],
        "dynia": [10, 5]
        # "plant3": [4, 8],
        # "plant4": [7, 14],
    }
    GROWTH_STAGES = ["nasiono", "średni", "dojrzały"]

    TILE_TO_GROWTH_STAGE = {
        "kalafior": [19, 41, 30],
        "melon": [29, 40, 31],
        "kapusta": [103, 104, 101],
        "owocQi": [204, 202, 200],
        "dynia": [304, 302, 300]
    }

    UPPER_LAYER = {
        31: 21,
        101: 102,
        104: 105,
        202: 203,
        200: 201,
        302: 303,
        300: 301
    }

    def hasUpperLayer(self):
        return self.getTexture() in self.UPPER_LAYER

    def getUpperLayer(self):
        return self.UPPER_LAYER[self.getTexture()]

    def needsWater(self):
        return not self.watered

    def isWatered(self):
        return self.watered

    def isMature(self):
        return self.growth_stage == 2

    def getGrowthStage(self):
        return self.growth_stage

    def getTexture(self):
        return self.TILE_TO_GROWTH_STAGE[self.species][self.growth_stage]

    def __init__(self, species, x, y, growth_stage, watered):
        self.species = species
        self.watered = watered
        self.growth_stage = growth_stage
        self.x = x
        self.y = y
        self.last_growth_time = time.time()

    @staticmethod
    def randomPlant(x, y, minXY, maxXY):
        if x < 3 or x > 18 or y < 3 or y > 18:
            return None
        if random.randint(0, 10) < 6:
            return None
        return Plant(random.choice([x for x in Plant.SPECIES_GROWTH_TIME.keys()]), x, y, random.randint(0, 2),
                     bool(random.getrandbits(1)))

    def water(self):
        self.watered = True

    def update_growth(self):
        if not self.watered:
            return False
        current_time = time.time()
        growth_times = self.SPECIES_GROWTH_TIME[self.species]
        for stage in range(1, len(self.GROWTH_STAGES)):
            required_time = growth_times[stage - 1]
            if current_time - self.last_growth_time >= required_time and self.growth_stage < stage:
                self.growth_stage = stage
                self.last_growth_time = current_time
                return True
        return False
