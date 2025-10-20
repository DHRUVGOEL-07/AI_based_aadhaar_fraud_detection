# --- Verhoeff algorithm for Aadhaar validation ---

# Multiplication table
d = [
    [0,1,2,3,4,5,6,7,8,9], [1,2,3,4,0,6,7,8,9,5],
    [2,3,4,0,1,7,8,9,5,6], [3,4,0,1,2,8,9,5,6,7],
    [4,0,1,2,3,9,5,6,7,8], [5,9,8,7,6,0,4,3,2,1],
    [6,5,9,8,7,1,0,4,3,2], [7,6,5,9,8,2,1,0,4,3],
    [8,7,6,5,9,3,2,1,0,4], [9,8,7,6,5,4,3,2,1,0]
]

# Permutation table
p = [
    [0,1,2,3,4,5,6,7,8,9], [1,5,7,6,2,8,3,0,9,4],
    [5,8,0,3,7,9,6,1,4,2], [8,9,1,6,0,4,3,5,2,7],
    [9,4,5,3,1,2,6,8,7,0], [4,2,8,6,5,7,3,9,0,1],
    [2,7,9,3,8,0,6,4,1,5], [7,0,4,6,9,1,3,2,5,8]
]

def verhoeff_validate(num: str) -> bool:
    """
    Validates a number string using the Verhoeff algorithm.
    Returns True if valid, False otherwise.
    """
    try:
        c = 0
        ## CHANGE: Reversed the string once at the beginning for clarity.
        reversed_num = num[::-1]
        for i, item in enumerate(reversed_num):
            c = d[c][p[i % 8][int(item)]]
        return c == 0
    except (ValueError, IndexError):
        # This will catch errors if the input string is not a digit.
        return False