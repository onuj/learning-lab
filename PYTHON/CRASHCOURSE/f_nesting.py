"""
Nesting Lists and Dictionaries
"""

# Create a list of dictionaries
pokemon_red = {
    "first_pokemon": "Nidoking",
    "second_pokemon": "Alakazam",
    "third_pokemon": "Lapras",
    "fourth_pokemon": "Arcanine",
    "fifth_pokemon": "Dragonite",
    "last_pokemon": "Snorlax",
}

pokemon_gold = {
    "first_pokemon": "Ampharos",
    "second_pokemon": "Espeon",
    "third_pokemon": "Heracross",
    "fourth_pokemon": "Donphan",
    "fifth_pokemon": "Crobat",
    "last_pokemon": "Feraligatr",
}

pokemon_games = [pokemon_red, pokemon_gold]

for pokemon in pokemon_games:
    print(pokemon)

# A list in a dictionary
pokemon = {"name": "eevee", "evolution": ["jolteon", "flareon", "vaporeon"]}

print(f"The pokmeon of interest: {pokemon['name'].title()}")
for evolution in pokemon["evolution"]:
    print(f"Eevee can evolve into a {evolution.title()}")
    if evolution.lower() == "jolteon":
        print(f"{evolution.title()} is my favorite Eevee evolution!")

# More examples
start_pokemon = {
    "bulbasaur": ["ivysuar", "venasuar"],
    "squirtle": ["wartortle", "blastoise"],
    "charmander": ["charmeleon", "charizard"],
}

for name, evolutions in start_pokemon.items():
    print(f"\n{name.title()} can evovle into the following pokemon:")
    for evolution in evolutions:
        print(f"{evolution.title()}")
