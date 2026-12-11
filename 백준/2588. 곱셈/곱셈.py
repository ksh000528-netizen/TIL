# 세자리 수 * 세자리 수 값 구하기

A = int(input())
B = list(map(int, input()))
Num_B = ''

for b in range(len(B)-1, -1, -1):
    print(A*B[b])

for i in B:
    Num_B += str(i)

print(A*int(Num_B))

