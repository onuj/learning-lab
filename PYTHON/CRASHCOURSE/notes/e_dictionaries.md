# E. Dictionaries

Source: `e_dictionaries.py`

## What a dictionary is

- A collection of **key: value** pairs in `{}`.
- Look up values by key, not by position.

```python
games = {
    "Persona 3": "Complete",
    "Persona 1": "Incomplete",
}
```

## Add, change, delete

- Add or change: `games["Pokemon Red"] = "Complete"`
- Delete a pair: `del games["Persona 1"]`

## Safe lookups with get()

- `games["missing"]` raises a `KeyError`.
- `games.get(key, default)` returns `default` instead
  (or `None` if no default is given).

```python
status = games.get("Pokemon Emerald", "Game entry does not exist.")
```

## Looping

- `for k, v in d.items():` - keys and values
- `for k in d:` or `for k in d.keys():` - keys only
- `for v in d.values():` - values only

```python
for game, status in games.items():
    print(f"Status for {game} is: {status}")
```

## Loop + if

```python
monsters = ["Pokemon Red", "Pokemon Gold"]
for game in games:
    print(f"Let's play {game.title()}")
    if game in monsters:
        print("You gotta catch 'em all!")
```

## Key takeaways

- Keys must be unique; assigning an existing key overwrites it.
- Prefer `get()` when a key might be missing.
