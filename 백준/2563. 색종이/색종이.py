# 색종이를 붙이고 그 붙인 모든 면에 영역 크기 출력

N = int(input())
Path =[[0] * 100 for _ in range(100)]

Start = [0] * N
for i in range(N):
    Start[i] = list(map(int, input().split()))

Count = 0

for i in range(N):
    for j in range(Start[i][0], Start[i][0]+10):
        for k in range(Start[i][1], Start[i][1]+10):
            if Path[j][k] == 0:
                Path[j][k] = 1
                Count += 1

print(Count)
