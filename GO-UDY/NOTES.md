# Go Programming Language

## Variable Declaration

The basic way of declaring variables is to include the type of datatype:
`var games string = 'Persona'`

The shorthand notation for the same exact thing is:
`games := 'Persona'`

## Slices and For Loops

### Slices

Slices in Go are basically dynamic lists. Arrays are fixed lists. The difference between slices in Go and lists in Python is that every element in a slice must be of same type.

```
Python list o
[12345, 'Street Name', 'City', 'State', 10101]

Go slice x
[12345, 'Street Name', 'City', 'State', 10101]

Go slice o
['12345', 'Street Name', 'City', 'State', '10101']
```

To properly declare the slice in Go, need to declare the type and items to pass:
`games :=[]string{"Persona"}`

To append new items into the slice, just use append():
`games = append(games, "Dragon Quest")`

### For Loops

Example of a for loop in Go:
```
for g, game := range games {
    fmt.Println(game)
}
```
This will output the value of games AND the index number of `g`. `:=` is used because `g` and `game` are new variables that need to be assigned from the `range` function. And after every iteration of one loop, the vars `g` and `game` are deleted so need to be recreated.
