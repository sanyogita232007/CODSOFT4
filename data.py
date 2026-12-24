import pandas as pd

movies = pd.DataFrame({
    'movie_id': range(1, 21),
    'title': [
        'The Matrix', 'Inception', 'Interstellar', 'The Godfather',
        'Pulp Fiction', 'Toy Story', 'Finding Nemo', 'The Dark Knight',
        'Forrest Gump', 'Shrek', 'Avengers', 'Titanic',
        'The Lion King', 'Gladiator', 'Joker', 'Frozen',
        'The Shawshank Redemption', 'Spider-Man', 'Coco', 'Django Unchained'
    ],
    'genres': [
        'action sci-fi hacker', 'action sci-fi thriller', 'sci-fi drama space',
        'crime drama mafia', 'crime drama nonlinear', 'animation family comedy',
        'animation family ocean', 'action crime thriller', 'drama romance history',
        'animation family comedy fantasy', 'action superhero sci-fi',
        'romance drama disaster', 'animation family musical', 'action drama history',
        'crime drama thriller', 'animation family musical', 'drama crime prison',
        'action superhero adventure', 'animation family music', 'action western crime'
    ],
    'year': [1999, 2010, 2014, 1972, 1994, 1995, 2003, 2008, 1994, 2001,
             2012, 1997, 1994, 2000, 2019, 2013, 1994, 2002, 2017, 2012]
})

ratings = {
    'Alice':   {1:5, 2:5, 3:4, 8:5, 11:4, 15:3},
    'Bob':     {4:5, 5:5, 9:4, 8:4, 14:5, 17:5},
    'Charlie': {6:5, 7:5, 10:5, 9:3, 13:5, 16:5, 19:5},
    'Diana':   {1:4, 2:5, 8:5, 5:4, 11:5, 18:4},
    'Eve':     {6:4, 7:5, 10:4, 3:4, 13:5, 19:5},
}