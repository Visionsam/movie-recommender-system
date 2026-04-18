import pandas as pd
import pickle
import os
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


movies = pd.DataFrame({
    "movie_id": [1,2,3,4,5,6],
    "title": ["Avatar","Titanic","Avengers","Batman","Superman","Spiderman"],
    "tags": [
        "alien future space",
        "ship love ocean",
        "hero team action",
        "dark hero gotham",
        "hero alien power",
        "hero spider action"
    ]
})


cv = CountVectorizer()
vectors = cv.fit_transform(movies['tags']).toarray()

# similarity


# create folder


# save files
pickle.dump(movies.to_dict(), open('movie_dict.pkl', 'wb'))
pickle.dump(open('similarity.pkl', 'wb'))

print("✅ Files created successfully!")