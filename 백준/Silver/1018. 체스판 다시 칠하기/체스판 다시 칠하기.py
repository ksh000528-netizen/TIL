# 8 * 8 체스판을 만들려고 하는데, 주어진 M * N 보트를 잘라서 붙일 때 칠해야하는 최소 개수를 구하는 프로그램

M, N = map(int, input().split())
Board = [list(map(str, input())) for _ in range(M)]
Black = 0
White = 0
def Cal(x, y):
    global Count, Sub_Count
    for i in range(x, x+8):
        Sub = ""
        Sub2 = ""
        if i != x:
            Sub = que[-1]
        if i != x:
            Sub2 = que2[-1]
        que = []
        que2 = []
        for j in range(y, y+8):
            if len(que) > 0:
                if que[-1] != Board[i][j]:
                    que.append(Board[i][j])
                else:
                    Count += 1
                    if Board[i][j] == 'B':
                        que.append('W')
                    else:
                        que.append('B')
            elif len(Sub) > 0:
                if Sub != Board[i][j]:
                    Count += 1
                    if Board[i][j] == 'B':
                        que.append('W')
                    else:
                        que.append('B')
                else:
                    que.append(Board[i][j])
            else:
                que.append(Board[i][j])


            if len(que2) > 0:
                if que2[-1] != Board[i][j]:
                    que2.append(Board[i][j])
                else:
                    Sub_Count += 1
                    if Board[i][j] == 'B':
                        que2.append('W')
                    else:
                        que2.append('B')
            elif len(Sub2) > 0:
                if Sub2 != Board[i][j]:
                    Sub_Count += 1
                    if Board[i][j] == 'B':
                        que2.append('W')
                    else:
                        que2.append('B')
                else:
                    que2.append(Board[i][j])
            else:
                Sub_Count += 1
                if Board[i][j] == 'B':
                    que2.append('W')
                else:
                    que2.append('B')
    if Count <= Sub_Count:
        return Count
    else:
        return Sub_Count

Min = 21e8
for k in range(M-7):
    for l in range(N-7):
        Count = 0
        Sub_Count = 0
        result = Cal(k, l)
        if Min > result:
            Min = result

print(Min)