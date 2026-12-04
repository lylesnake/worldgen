from worldgen import WorldGen
import biomes as biomes
import os

def main():
    width = 20
    height = 20
    seed = input("Enter seed or leave blank to generate randomly.\n> ")


    world = WorldGen(width=width, height=height, seed=seed or None)
    world.generate_more()
    print(f"Generated world with seed {world.seed}")


    world.export_png()

if __name__ == "__main__":
    main()