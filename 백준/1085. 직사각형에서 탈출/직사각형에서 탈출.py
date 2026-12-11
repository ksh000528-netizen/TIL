# 한수의 위치에서 가장 가까운 경계션을 찾아가는 프로그램

x, y, w, h = map(int, input().split())

Min = 21e8

for K in range(4):
    Now = 0
    Y = y
    X = x
    for _ in range(1000):
        if Y == 0 or Y == h or X == 0 or X == w:
            if Min > Now:
                Min = Now
            break
        if K == 0:
            X += 1
        elif K == 1:
            X -= 1
        elif K == 2:
            Y += 1
        elif K == 3:
            Y -= 1
        Now += 1

print(Min)
