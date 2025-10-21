import pygame
from PIL import Image
import random
import numpy as np
from tensorflow.keras.models import load_model

import classes.data
from classes.tractor import Tractor
from classes.plants import Plant
from classes.decisionTree import treelearn, printTree
import classes.data as data

import json

model = load_model("classifier.h5")

def get_realistic_crop_image(plant_texture_id):
    mapping = {
        31: "train/test_m.jpg",
        30: "train/test_k.jpg",
    }
    image_path = mapping.get(plant_texture_id)
    if not image_path:
        return None

    img = Image.open(image_path).resize((64, 64)).convert('RGB')
    img_arr = np.array(img) / 255.0
    return img_arr

def predict_crop(image_surface):
    raw_str = pygame.image.tostring(image_surface, 'RGB')
    img = Image.frombytes('RGB', image_surface.get_size(), raw_str)
    img = img.resize((64, 64)).convert('RGB')
    img_arr = np.array(img) / 255.0

    prediction = model.predict(np.expand_dims(img_arr, axis=0), verbose=0)[0]
    predicted_class = np.argmax(prediction)

    with open('class_indices.json') as f:
        class_labels = json.load(f)
    label_map = {int(v): k for k, v in class_labels.items()}

    #print("Prediction vector:", prediction)
    #print("Label map:", label_map)

    return label_map[predicted_class]

def generateWetLayer(dataLayer):
    wet_patch = [[0 for _ in range(21)] for _ in range(21)]
    for x in range(3, 18):
        for y in range(3, 18):
            if dataLayer[x][y] and dataLayer[x][y].watered:
                wet_patch[x][y] = 69
    return wet_patch


def generateFruitTextureLayer(dataLayer):
    crops = [[0 for _ in range(21)] for _ in range(21)]
    for x in range(3, 18):
        for y in range(3, 18):
            if dataLayer[x][y]:
                crops[x][y] = dataLayer[x][y].getTexture()
    return crops


def generateFruitHeadLayer(crops_1):
    crops_2 = [[0 for _ in range(21)] for _ in range(21)]
    for x in range(3, 18):
        for y in range(3, 18):
            if crops_1[x][y] == 31:
                crops_2[x - 1][y] = 21
    return crops_2


def createAssets():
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


def generateSingleSprite(source, x, y, width, height, name):
    sheet = Image.open(f"assets/{source}")
    sheet.crop((x, y, x + width, y + height)).save(f"assets/generated/{name}_{source}")


def generateSprite(source, spriteHeight, spriteWidth):
    sheet = Image.open(f"assets/{source}")
    columns = sheet.width // spriteWidth
    rows = sheet.height // spriteHeight
    sprites = []
    for row in range(rows):
        for col in range(columns):
            left = col * spriteWidth
            upper = row * spriteHeight
            right = left + spriteWidth
            lower = upper + spriteHeight
            sprites.append(sheet.crop((left, upper, right, lower)))
    for i, sprite in enumerate(sprites):
        sprite.save(f"assets/generated/{i}_{source}")


def loadTextureMap(source):
    textureMap = []
    with open(source, "r") as file:
        for line in file:
            row = [int(character) for character in line.split()]
            textureMap.append(row)
    return textureMap


def testRender(data):
    crops_1 = generateFruitTextureLayer(data)
    tractor_layer = [[0 for _ in range(21)] for _ in range(21)]

    mapsToRender = [
        loadTextureMap("assets/background.txt"),
        loadTextureMap("assets/textureMap.txt"),
        generateWetLayer(data),
        crops_1,
        generateFruitHeadLayer(crops_1),
        tractor_layer
    ]

    pygame.init()
    scale = 2
    window_size = (21 * 16 * scale, 21 * 16 * scale)
    screen = pygame.display.set_mode(window_size)
    assets = createAssets()
    loadedAssets = {
        k: pygame.transform.scale(pygame.image.load(v), (16 * scale, 16 * scale))
        for k, v in assets.items()
    }

    # Debug brakujących assetów
    missing_ids = set()
    for drawMap in mapsToRender:
        for row in drawMap:
            for tile in row:
                if tile != 0 and tile not in loadedAssets:
                    missing_ids.add(tile)
    if missing_ids:
        print(f"[!] Brakujące tekstury dla ID: {sorted(missing_ids)}")

    tractor = Tractor(random.randint(3, 18), random.randint(3, 18))
    tractor.teachModel(classes.data.trainingExamples, classes.data.attributes, classes.data.defaultClass)

    tractor_img = pygame.image.load("assets/tractor_front1.png")
    tractor_img = pygame.transform.scale(tractor_img, (16 * scale, 16 * scale))
    tractor_imgs = {
        "up": tractor_img,
        "right": pygame.transform.rotate(tractor_img, -90),
        "down": pygame.transform.rotate(tractor_img, 180),
        "left": pygame.transform.rotate(tractor_img, 90)
    }

    running = True
    clock = pygame.time.Clock()

    while running:
        screen.fill((0, 0, 0))

        anyGrow = False
        for row in data:
            for plant in row:
                if plant and plant.update_growth():
                    anyGrow = True
        if anyGrow:
            newLayer = generateFruitTextureLayer(data)
            mapsToRender[3] = newLayer
            mapsToRender[4] = generateFruitHeadLayer(newLayer)

        if not tractor.path:
            path = tractor.findPath(data)
            if path:
                tractor.setPath(path[1:])

        tractor.step(data)

        for drawMap in mapsToRender:
            for y, row in enumerate(drawMap):
                for x, tile in enumerate(row):
                    if tile != 0:
                        img = loadedAssets.get(tile)
                        if img:
                            renderX = x * 16 * scale
                            renderY = y * 16 * scale
                            if img.get_height() > 16 * scale:
                                renderY -= img.get_height() - (16 * scale)
                            screen.blit(img, (renderX, renderY))

        renderX = tractor.x * 16 * scale
        renderY = tractor.y * 16 * scale
        screen.blit(tractor_imgs[tractor.direction], (renderX, renderY))

        plant = data[tractor.y][tractor.x]
        if plant and plant.getTexture() in [30, 31]:  # lub inna liczba/identyfikator dla melon/kalafior
            texture_id = plant.getTexture()
            img_arr = get_realistic_crop_image(texture_id)

            if img_arr is not None:
                prediction = model.predict(np.expand_dims(img_arr, axis=0), verbose=0)[0]
                predicted_class = np.argmax(prediction)

                with open('class_indices.json') as f:
                    class_labels = json.load(f)
                label_map = {int(v): k for k, v in class_labels.items()}

                print("*"*15)
                print("Prediction vector:", prediction)
                print(f"Traktorek stoi na: {label_map[predicted_class]}")
                print("*" * 15)

        goal_x, goal_y = tractor.findGoal(data)
        rect_x = goal_x * 16 * scale
        rect_y = goal_y * 16 * scale
        pygame.draw.rect(screen, (255, 0, 0), (rect_x, rect_y, 16 * scale, 16 * scale), 2)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        clock.tick(2)

    pygame.quit()


def generateRandomFruitLayer():
    return [[Plant.randomPlant(x, y) for x in range(21)] for y in range(21)]


def main():
    dataLayer = generateRandomFruitLayer()
    testRender(dataLayer)


if __name__ == "__main__":
    generateSprite("cropSheet.png", 16, 16)
    generateSprite("springSheet.png", 16, 16)
    generateSprite("dirtSheet.png", 16, 16)
    main()
