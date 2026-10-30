# B. Lists and Tuples

Source: `b_lists_tuples.py`

## What a list is

- An ordered, **mutable** collection in square brackets.
- Index starts at `0`; `-1` is the last item.
- Lists shine when data is not known until the program runs.

## Modifying a list

- Change in place: `games[0] = "Pokemon"`
- Add to end: `games.append(item)`
- Add at a position: `games.insert(index, item)`

```python
rpg_games = ["Final Fantasy", "Dragon Quest", "Persona"]
rpg_games[0] = "Pokemon"
rpg_games.append("Final Fantasy")
rpg_games.insert(2, "Star Ocean")
```

## Removing items

- `del games[i]` - delete by index; the value is gone.
- `games.pop()` - remove the LAST item and return it.
- `games.pop(i)` - remove item at index `i` and return it.
- `games.remove(value)` - remove first matching value.

Rule of thumb: use `del` when you no longer need the value,
`pop()` when you want to use it after removing it.

```python
consoles = ["NES", "SNES", "N64", "Wii", "Switch", "Switch 2"]
latest = consoles.pop()
print(latest)        # Switch 2
print(type(latest))  # <class 'str'>
```

## Tuples (related)

- Like a list but **immutable**, written with `()`.
- Use for values that must not change, e.g. `dims = (200, 50)`.
- You cannot assign `dims[0] = 10`, but you can re-assign the
  whole variable.

## Key takeaways

- Lists = changeable sequence; tuples = fixed sequence.
- `pop()` returns the removed element (its own type).
