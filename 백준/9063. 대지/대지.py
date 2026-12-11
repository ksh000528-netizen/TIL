# 한변의 길이가 1인 정사각형을 N까지 이어뷩고 둘레 구하기

N = int(input())

Jade_bead = [list(map(int, input().split()))for _ in range(N)]

Max_South = 21e8
Max_North = -21e8
Max_East = 21e8
Max_West = -21e8

for i in range(len(Jade_bead)):
    if Max_South > Jade_bead[i][0]:
        Max_South = Jade_bead[i][0]
    if Max_North < Jade_bead[i][0]:
        Max_North = Jade_bead[i][0]
    if Max_East  > Jade_bead[i][1]:
        Max_East = Jade_bead[i][1]
    if Max_West < Jade_bead[i][1]:
        Max_West = Jade_bead[i][1]

print((Max_North - Max_South) * (Max_West- Max_East))
