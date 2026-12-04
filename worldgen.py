import os
from pathlib import Path
import random
import biomes as biomes
from PIL import Image, ImageDraw


class WorldGen:
    def __init__(self, width=10, height=10, seed=None):
        # height and width can be set by the caller or use the default 
        self.width = width
        self.height = height
        self.seed = seed or random.randint(1000, 9999)
        random.seed(self.seed)

        # initialize the maps to empty
        self.biome_map = [["" for _ in range(width)] for _ in range(height)]
        self.elevation_map = [[0 for _ in range(width)] for _ in range(height)]
        self.precipitation_map = [[0 for _ in range(width)] for _ in range(height)]
        self.emoji_map = [["" for _ in range(width)] for _ in range(height)]

    def get_seed(self):
        return self.seed

    
    def _copy_self(self, temp, map): 
        """Makes a copy of the map. Create temp BEFORE calling this"""
        
        if map == "elevation":
            for y in range(self.height):
                for x in range(self.width): 
                    temp[y][x] = self.elevation_map[y][x]

        elif map == "precipitation":
            for y in range(self.height):
                for x in range(self.width): 
                    temp[y][x] = self.precipitation_map[y][x]

        else:
            print("ERROR: Cannot copy unrecognized map type.")
    
         
    def calculate_elevations(self, rate):
        """override rate to change how smooth the environment is"""
        # start with a random set of heights
        map = "elevation"
        for y in range(self.height):
            for x in range(self.width):
                self.elevation_map[y][x] = random.randint(0, 100)


        # make a copy for calculations
        temp = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self._copy_self(temp, map=map)

        # average it out rate number of times
        for _ in range(rate):
            for y in range(self.height):
                for x in range(self.width):
                    self._average_cell(temp, y, x, map=map)
                    temp[y][x] = self.elevation_map[y][x]
                    # print(f"temp cell y, x = {temp[y][x]} | {y}, {x}")


    def calculate_precipitation(self, rate):
            """override rate to change how smooth the environment is"""
            # start with a random set of heights
            map = "precipitation"
            for y in range(self.height):
                for x in range(self.width):
                    self.precipitation_map[y][x] = random.randint(0, 100)
    
            # make a copy for calculations
            temp = [[0 for _ in range(self.width)] for _ in range(self.height)]
            self._copy_self(temp, map=map)
    
            # average it out rate number of times
            for _ in range(rate):
                for y in range(self.height):
                    for x in range(self.width):
                            self._average_cell(temp, y, x, map=map)
                temp[y][x] = self.precipitation_map[y][x]

    def _average_cell(self, temp, y, x, map):
        """Averages a cell in a grid with the values 
        of nearby cells without running off the grid.
        Create a temp for copying before calling this function."""
        cell_sum = 0
        counter = 0
        for neighbor_y in range(max(0, y - 1), min(self.height, y + 2)):
            for neighbor_x in range(max(0, x - 1), min(self.width, x + 2)):
                cell_sum += temp[neighbor_y][neighbor_x]
                counter += 1
        
        cell = cell_sum / counter

        if map == "elevation":
            self.elevation_map[y][x] = int(cell)
        elif map == "precipitation":
            self.precipitation_map[y][x] = int(cell)
        else:
            if map =="elevation":
                self.elevation_map[y][x] = 50
            elif map == "precipitation":
                self.precipitation_map[y][x] = 50
    
    
    def print_biomes(self):
        """Prints the human readable label of the biome"""
        for y in range(self.height):
            for x in range(self.width):
                print(self.biome_map[y][x], end=", ")
            print()

                
    def export_png(self, cell_size=64):
        """Creates a png image of the newly generated world. 
        Uses the biome tile images in assets/ to generate the world.
        
        Important: cell size should be the same dimensions as the image. 
        The default is 64 because the assets are 64x64 pixels."""

        p = Path(__name__).resolve()
        
        root_dir = p.parent
        assets = root_dir / "assets"
        save_path = root_dir / "saved_worlds" / f"{self.seed}.png"

        img_width = self.width * cell_size
        img_height = self.height * cell_size
        
        # Make an empty map just in case there is a 
        # problem with the image pasting, there won't be 
        # gaps or holes in the map 
        world_map = Image.new("RGB", (img_width, img_height))
        draw = ImageDraw.Draw(world_map)
        for y in range(self.height):
            for x in range(self.width):
                draw.rectangle([
                    x*cell_size,
                    y*cell_size,
                    self.height*cell_size,
                    self.width*cell_size
                ],
                fill=(168,148,119))

        # create a dict of images to use for the map
        biome_images = {}

        for biome in biomes.BIOMES:
            biome_subfolder_path = os.path.join(assets, biome)
            if biome != "beach":
                image_filename = os.listdir(biome_subfolder_path)[0] # first image from folder
                full_path = os.path.join(biome_subfolder_path, image_filename)
         
                full_path = os.path.normpath(full_path)
                biome_images[biome] = full_path

        # use the biome_images dict to paste the tile into the full image
        for y in range(self.height): 
            for x in range(self.width): 
                if len(self.biome_map[y][x].split()) != 2:
                    biome = self.biome_map[y][x]
                    
                    with Image.open(biome_images[biome]) as tile: 
                        world_map.paste(tile, (x * cell_size, y * cell_size))

                else:
                    try:
                        # beach biomes are named "beach #" and beach pngs are named "/beach/#/"
                        beach_path = f"{self.biome_map[y][x].split()[0]}/{self.biome_map[y][x].split()[1]}.png"
                        with Image.open(os.path.join(assets, beach_path)) as tile:
                            world_map.paste(tile, (x * cell_size, y * cell_size))
                    except:
                        beach_path = f"beach/00.png" # the fallback beach
                        with Image.open(os.path.join(assets, beach_path)) as tile:
                            world_map.paste(tile, (x * cell_size, y * cell_size))
        try: 
            world_map.save(save_path)
            print(save_path)
            return save_path
        except Exception as e:
            msg = f"Could not export png. Reason:\n{e}"
            print(msg)
            return msg

    def print_heights(self):
        for y in range(self.height):
            for x in range(self.width):
                print(self.elevation_map[y][x], end=", ")
            print()

    def print_precipitation(self):
        for y in range(self.height):
            for x in range(self.width):
                print(self.precipitation_map[y][x], end=", ")
            print()


    def set_coastline(self, y, x):
        """ Using bitmasking to find the ocean and draw the coast """
        valid_for_y = range(max(0, y - 1), min(self.height, y + 2))
        valid_for_x = range(max(0, x - 1), min(self.width, x + 2))
        
        directions = {
                     #  0,  1,  2
            "north": (y - 1, x, 1), # 0001
            "east": (y, x + 1, 2),  # 0010
            "south": (y + 1, x, 4), # 0100
            "west": (y, x - 1, 8),  # 1000
        }

        mask = 0

        for direction, coordinate in directions.items():
            if coordinate[0] in valid_for_y and coordinate[1] in valid_for_x:
                if self.biome_map[coordinate[0]][coordinate[1]] == "ocean":

                    # the bitwise OR operator is similar to addition but not quite
                    #    0010 (2)     1000 (8)
                    #  | 0100 (4)   | 0100 (4)
                    # --------     -------- 
                    #    0110 (6)     1100 (12)

                    mask |= coordinate[2]
                    self.biome_map[y][x] = f"beach {mask}"
                    
    def set_biomes(self):
        elevation_ranges = [ 
            (range(62, 101), "mountain"),
            (range(0, 40), "ocean"),
        ]

        precipitation_ranges = [
            (range(0, 30), "desert"),
            (range(30, 44), "meadow"),
            (range(44, 53), "deciduous_forest"),
            (range(53, 65), "hills"),
            (range(65, 101), "evergreen_forest")
        ]

        for y in range(self.height): 
            for x in range(self.width):

                # first set extremes: mountain and ocean 
                for elevation_range, biome_e in elevation_ranges:
                    if self.elevation_map[y][x] in elevation_range:
                        self.biome_map[y][x] = biome_e
                    else:
                        # precipitation derived biomes
                        for precip, biome_p in precipitation_ranges:
                            if self.precipitation_map[y][x] in precip:
                                if self.biome_map[y][x] not in ("mountain", "ocean"):
                                    self.biome_map[y][x] = biome_p


        # if my neighbor's biome is ocean and I am land, make me a beach
        for y in range(self.height): 
            for x in range(self.width):
                if self.biome_map[y][x] != "ocean": 
                    self.set_coastline(y, x)
                    

    def generate_more(self, rate=2):
        """Version 2 of worldgen. I call this method 'Toby Noise' """
        self.calculate_elevations(rate)
        self.calculate_precipitation(rate)
        self.set_biomes()



    
        
