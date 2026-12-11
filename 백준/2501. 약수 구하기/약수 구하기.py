P, K = map(int, input().split())
P_factor = []

for i in range(1, P+1):
    if P % i == 0:
        P_factor.append(P//i)

P_factor.sort()
K -= 1

if K >= len(P_factor):
    print(0)
else:
    print(P_factor[K])
