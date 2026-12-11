M = int(input())
N = int(input())

Prime_Number = []
for i in range(M, N+1):
    if i == 1 or i == 0:
        continue
    result = []
    for j in range(1, i+1):
        if i % j == 0:
            result.append(i//j)
    if len(result) == 2:
        Prime_Number.append(result[0])

P_Sum = 0
P_Min = 21e8
if len(Prime_Number) == 0:
    print(-1)
else:
    for P in Prime_Number:
        P_Sum += P
        if P_Min >= P:
            P_Min = P

    print(P_Sum)
    print(P_Min)
