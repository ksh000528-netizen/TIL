while True:
    n = int(input())
    if n == -1:
        break
    n_factor = []
    for i in range(1, n+1):
        if n % i == 0:
            n_factor.append(n//i)

    n_factor.sort()
    n_factor.pop()
    factor_Sum = 0
    for j in range(len(n_factor)):
        factor_Sum += n_factor[j]
    if n == factor_Sum:
        print(f"{n} = {n_factor[0]}", end = "")
        for f in range(1, len(n_factor)):
            print(f" + {n_factor[f]}", end = "")
        print()
    else:
        print(f"{n} is NOT perfect.")
