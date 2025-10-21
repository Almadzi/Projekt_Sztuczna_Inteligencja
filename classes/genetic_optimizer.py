import random
import copy

from classes.tractor import Tractor
from classes.plants import Plant
from classes.decisionTree import treelearn
import classes.data as data
from main import generateRandomFruitLayer

POPULATION_SIZE = 50
MUTATION_RATE = 0.1
CROSSOVER_RATE = 0.8
GENERATIONS = 30
SIMULATION_STEPS = 500


def calculate_fitness(chromosome_thresholds):
    thresholds_map = {
        "fuel_low": chromosome_thresholds[0], "fuel_medium": chromosome_thresholds[1],
        "water_low": chromosome_thresholds[2], "water_medium": chromosome_thresholds[3],
        "plants_many": chromosome_thresholds[4], "plant_dist_far": chromosome_thresholds[5],
        "plant_dist_medium": chromosome_thresholds[6], "dry_plant_dist_far": chromosome_thresholds[7],
        "dry_plant_dist_medium": chromosome_thresholds[8], "base_dist_far": chromosome_thresholds[9],
        "base_dist_medium": chromosome_thresholds[10]
    }

    dataLayer = generateRandomFruitLayer()
    tractor = Tractor(random.randint(3, 18), random.randint(3, 18), thresholds=thresholds_map)
    tractor.teachModel(data.trainingExamples, data.attributes, data.defaultClass)

    collected_plants = 0
    for _ in range(SIMULATION_STEPS):
        for row in dataLayer:
            for plant in row:
                if plant:
                    plant.update_growth()
        initial_plant_count = len([p for row in dataLayer for p in row if p is not None])
        tractor.step(dataLayer)
        final_plant_count = len([p for row in dataLayer for p in row if p is not None])

        if final_plant_count < initial_plant_count:
            collected_plants += (initial_plant_count - final_plant_count)

    return collected_plants


def roulette_wheel_selection(population, fitness_scores):
    total_fitness = sum(fitness_scores)
    if total_fitness == 0:
        return random.choice(population)
    pick = random.uniform(0, total_fitness)
    current = 0
    for individual, fitness in zip(population, fitness_scores):
        current += fitness
        if current > pick:
            return individual
    return population[-1]


def crossover(parent1, parent2):
    if random.random() < CROSSOVER_RATE:
        point = random.randint(1, len(parent1) - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2
    return parent1, parent2


def mutate(chromosome):
    mutated_chromosome = []
    for gene in chromosome:
        if random.random() < MUTATION_RATE:
            change = random.uniform(-0.2, 0.2)
            new_gene = int(gene * (1 + change))
            mutated_chromosome.append(max(1, new_gene))
        else:
            mutated_chromosome.append(gene)
    return mutated_chromosome

def main_ga():
    population = []
    default_thresholds = [44, 70, 30, 70, 100, 13, 6, 12, 6, 30, 15]
    for _ in range(POPULATION_SIZE):
        new_chromosome = [int(g * random.uniform(0.5, 1.5)) for g in default_thresholds]
        population.append(new_chromosome)

    for gen in range(GENERATIONS):
        print(f"--- Generacja {gen + 1}/{GENERATIONS} ---")
        fitness_scores = [calculate_fitness(ind) for ind in population]
        best_fitness_in_gen = max(fitness_scores)
        best_individual_index = fitness_scores.index(best_fitness_in_gen)
        best_individual = population[best_individual_index]
        print(f"Najlepszy wynik w tej generacji: {best_fitness_in_gen}")
        print(f"Najlepszy osobnik: {best_individual}")
        new_population = []
        new_population.append(copy.deepcopy(best_individual))

        while len(new_population) < POPULATION_SIZE:
            parent1 = roulette_wheel_selection(population, fitness_scores)
            parent2 = roulette_wheel_selection(population, fitness_scores)

            child1, child2 = crossover(parent1, parent2)

            new_population.append(mutate(child1))
            if len(new_population) < POPULATION_SIZE:
                new_population.append(mutate(child2))

        population = new_population

    print("\n--- Zakończono optymalizację ---")
    final_fitness_scores = [calculate_fitness(ind) for ind in population]
    best_overall_fitness = max(final_fitness_scores)
    best_overall_individual = population[final_fitness_scores.index(best_overall_fitness)]
    print(f"Najlepszy znaleziony zestaw progów: {best_overall_individual}")
    print(f"Z wynikiem (fitness): {best_overall_fitness}")


if __name__ == "__main__":
    main_ga()