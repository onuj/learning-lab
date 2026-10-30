# F. Nesting Lists and Dictionaries

Source: `f_nesting.py`

## A list of dictionaries

- Each dict describes one thing; the list holds many of them.

```python
pokemon_games = [pokemon_red, pokemon_gold]
for team in pokemon_games:
    print(team)
```

## A list inside a dictionary

- A key can map to a list when one item has many values.
- Access with `dict[key]`, then loop over it.

```python
pokemon = {"name": "eevee",
           "evolution": ["jolteon", "flareon", "vaporeon"]}
print(pokemon["name"].title())
for evo in pokemon["evolution"]:
    print(f"Eevee can evolve into a {evo.title()}")
```

Note: inside an f-string with double quotes, use single
quotes for the key: `f"{pokemon['name']}"`.

## Dictionary of lists + nested loops

- Outer loop: walk `.items()` of the dictionary.
- Inner loop: walk the list stored in each value.

```python
starters = {
    "bulbasaur": ["ivysaur", "venusaur"],
    "squirtle": ["wartortle", "blastoise"],
}
for name, evolutions in starters.items():
    print(f"{name.title()} evolves into:")
    for evo in evolutions:
        print(evo.title())
```

## Key takeaways

- Nest when data has structure: list of dicts, dict of lists,
  or even dict of dicts.
- Keep nesting shallow; deep nesting is hard to read.
