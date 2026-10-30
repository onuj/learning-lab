# D. if Statements

Source: `d_if_statements.py`

## Membership tests

- `in` / `not in` check whether a value is in a list.

```python
if game not in games_completed:
    print(f"You have not beaten {game} yet.")
```

## Comparison operators

- `==`, `!=`, `<`, `<=`, `>`, `>=`
- Combine with `and` / `or`.

## if / else

- Exactly one of the two blocks runs.

```python
if age >= 18:
    print("Old enough")
else:
    print("Not yet")
```

## if / elif / else chain

- Checked top to bottom; the FIRST true test wins, the rest
  are skipped.
- Set a value in each branch, act on it once afterwards.

```python
if age < 5:
    price = 0
elif age < 50:
    price = 40
elif age < 65:
    price = 20
else:
    price = 10
print(f"Your admission cost is ${price}.")
```

## if inside a loop (multiple lists)

- Loop over one list, test against another.

```python
for topping in requested_toppings:
    if topping in available_toppings:
        print(f"Adding {topping}.")
    else:
        print(f"Sorry, we don't have {topping}.")
```

## Key takeaways

- Use separate `if`s when several conditions can all be true.
- Use `elif` when only one branch should run.
