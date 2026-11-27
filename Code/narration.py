"""Voice-over script for the Linear Transformations video.

Each scene is a list of narration segments ("cues"). The animation code in
scenes.py starts the visuals for segment i when segment i begins to be
spoken, using the time slots computed in timing.py. Read this script as your
voice-over (a timestamped copy is in Script_with_timestamps.pdf).
"""

NARRATION = {
    "S0_Title": [
        "In this video, we'll see what a matrix actually does to space, "
        "by watching a linear transformation move the whole plane.",
    ],
    "S1_Hook": [
        "Here is a grid, with a simple shape drawn on it.",
        "Now watch. The whole plane stretches and tilts, and the shape moves with it. "
        "Yet the grid lines stay straight, and evenly spaced.",
        "This entire motion is described by just four numbers, in a two by two matrix. "
        "How can four numbers control every point of the plane? "
        "Linear transformations explain it.",
    ],
    "S2_Concept": [
        "A transformation T takes each input vector v, and returns an output vector, T of v.",
        "T is linear if it respects addition and scaling: "
        "T of u plus v equals T of u plus T of v, and T of c v equals c times T of v.",
        "Every vector is built from two basis vectors: i hat, which is one, zero, and j hat, "
        "which is zero, one. The vector x, y is x times i hat plus y times j hat.",
        "So by linearity, T of v is x times T of i hat, plus y times T of j hat. "
        "Once we know where i hat and j hat land, we know everything. "
        "We write those landing spots as the columns of a matrix A, and then T of v equals A v.",
        "By the end, you'll be able to read a transformation from its matrix, "
        "compute where any vector lands, and explain how the determinant measures area.",
    ],
    "S3_Intuition": [
        "Take the matrix A with columns two, one, and minus one, one. "
        "Before anything moves, here is i hat in green, and j hat in red.",
        "The first column says i hat lands on two, one. "
        "The second column says j hat lands on minus one, one.",
        "Now apply the transformation. Every point moves, but the origin stays fixed, "
        "grid lines stay straight and parallel, and evenly spaced lines stay evenly spaced. "
        "That is what linear looks like.",
        "And i hat and j hat end up exactly on the columns of A.",
    ],
    "S4_Example": [
        "Now let's find where the vector v, equal to one, two, lands.",
        "Think of v as a recipe: one step along i hat, then two steps along j hat.",
        "After the transformation, we follow the same recipe with the new basis vectors: "
        "one copy of two, one, plus two copies of minus one, one. "
        "That is two, one, plus minus two, two, which gives zero, three.",
        "The matrix product agrees. Row one: two times one, plus minus one times two, is zero. "
        "Row two: one times one, plus one times two, is three. So A v equals zero, three.",
        "Notice that both the length and the direction of v changed. "
        "A linear map can stretch, rotate and shear vectors, while keeping the grid intact.",
    ],
    "S5_Determinant": [
        "What about area? The unit square, built on i hat and j hat, has area one. "
        "After the transformation, it becomes the parallelogram built on the two columns.",
        "Its area is the determinant: two times one, minus minus one times one, which is three. "
        "So every region in the plane has its area multiplied by three.",
        "The sign matters too. Here the determinant is positive, so orientation is kept: "
        "j hat is still counterclockwise from i hat. A negative determinant would flip the plane, like a mirror.",
        "Four famous examples. A rotation and a shear keep area, with determinant one. "
        "A reflection has determinant minus one. "
        "And a projection squashes the plane onto a line, with determinant zero.",
    ],
    "S6_Summary": [
        "To summarize. One: a linear transformation keeps the origin fixed, "
        "and grid lines straight, parallel and evenly spaced. "
        "Two: the columns of A are where i hat and j hat land, so A v is a combination of the columns. "
        "Three: the determinant tells how area scales, and its sign tells whether orientation flips.",
        "Thanks for watching!",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
