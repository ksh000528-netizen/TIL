N = int(input())
Number_list = list(map(int, input().split()))
Count = 0

for K in Number_list:
    if K == 1:
        continue

    result = []
    for i in range(1, K+1):
        if K % i == 0:
            result.append(K//i)
    if len(result) == 2:
        Count += 1

print(Count)
