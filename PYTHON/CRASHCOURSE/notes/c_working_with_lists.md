# C. Working with Lists

Source: `c_working_with_lists.py`

## Slicing

- `list[start:end]` - items from `start` up to (not incl.) `end`.
- `list[:3]` - first three items.
- `list[-2:]` - last two items.
- A slice is a new list.

```python
arts = ["Judo", "BJJ", "Wrestling", "Boxing", "Muay Thai"]
arts[:3]   # ['Judo', 'BJJ', 'Wrestling']
arts[-2:]  # ['Boxing', 'Muay Thai']
```

## Looping over a slice

- Slice the LIST, not each item.
- `martial_art[:3]` slices the string -> first 3 letters (wrong).
- `martial_arts[:3]` slices the list -> first 3 items (right).

```python
for art in martial_arts[:3]:
    print(art.title())
```

## Copying a list

- `copy = original[:]` makes a real, independent copy.
- `copy = original` does NOT copy: both names point to the
  same list, so changes show up in both.

## List comprehensions

- Build a list in one line: `[expression for item in iterable]`.
- `range(2, 11)` gives 2..10 (end is excluded).

```python
squares = [value**2 for value in range(2, 11)]
# [4, 9, 16, 25, 36, 49, 64, 81, 100]
```

## Key takeaways

- Slice end index is exclusive.
- Use `[:]` to copy; plain `=` only aliases.
