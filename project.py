import pygame

from classes.plantLayer import PlantLayer
from classes.tractor import Tractor
import classes.data


def loadTextureMap(source):
    textureMap = []
    with open(source, "r") as file:
        for line in file:
            row = [int(character) for character in line.split()]
            textureMap.append(row)
    return textureMap


global backGroundLayers
backGroundLayers = [
    loadTextureMap("assets/background.txt"),
    loadTextureMap("assets/textureMap.txt"),
]


def generateRenderLayers(dataLayer: PlantLayer, tractorLayer: Tractor):
    layers = []
    layers.extend(backGroundLayers)
    layers.extend(dataLayer.generateLayers())
    return layers


def createAssets():
    # Loading needed assets
    textures = {}
    with open("assets/assetsMap.txt", "r") as file:
        for line in file:
            split = line.split()
            source = split[0]
            fromNum = split[1]
            toNum = int(split[2])
            image = f"assets/generated/{fromNum}_{source}"
            textures[toNum] = image
    return textures


def main():
    # Preparing plant dataLayer and Tractor class
    plantLayer = PlantLayer()
    tractor = Tractor(plantLayer)
    tractor.teachModel(classes.data.trainingExamples, classes.data.attributes, classes.data.defaultClass)

    # Preparing game engine
    pygame.init()
    window_size = (plantLayer.width * 16 * plantLayer.scale, plantLayer.height * 16 * plantLayer.scale)
    screen = pygame.display.set_mode(window_size)
    assets = createAssets()
    loadedAssets = {
        k: pygame.transform.scale(pygame.image.load(v), (16 * plantLayer.scale, 16 * plantLayer.scale))
        for k, v in assets.items()
    }

    running = True
    clock = pygame.time.Clock()

    while running:
        screen.fill((0, 0, 0))
        layers = generateRenderLayers(plantLayer, tractor)

        tractor.tick()

        for drawMap in layers:
            for y, row in enumerate(drawMap):
                for x, tile in enumerate(row):
                    if tile != 0:
                        img = loadedAssets.get(tile)
                        if img:
                            renderX = x * 16 * plantLayer.scale
                            renderY = y * 16 * plantLayer.scale
                            if img.get_height() > 16 * plantLayer.scale:
                                renderY -= img.get_height() - (16 * plantLayer.scale)
                            screen.blit(img, (renderX, renderY))

        tractor.renderOnScreen(screen)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        clock.tick(2)

    pygame.quit()


if __name__ == "__main__":
    main()
