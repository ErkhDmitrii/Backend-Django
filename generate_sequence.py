def generate_sequence(n):
    result = []
    i = 1
    while len(result) < n:
        result.extend([i] * i)
        i += 1
    return result[:n]


n = 15
print(generate_sequence(n)) 