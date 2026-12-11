# N*M 배열이 2개 주어지고 더해서 출력하기

N, M = map(int, input().split())
A = [0] * N
B = [0] * N

for i in range(N):
    A[i] = list(map(int, input().split()))

for i in range(N):
    B[i] = list(map(int, input().split()))

C = [[0] * M for _ in range(N)]
for i in range(N):
    for j in range(M):
        C[i][j] = (A[i][j])
        C[i][j] += (B[i][j])
        print(C[i][j], end = " ")
    print()
