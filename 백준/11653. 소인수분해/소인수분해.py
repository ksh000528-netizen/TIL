N = int(input())

if N != 1:
    D = 2
    while D * D <= N:
        if N % D == 0:
            print(D)
            N = N // D
        else:
            D += 1
    if N > 1:
        print(N)
