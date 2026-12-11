# 삼각형의 세 변을 받고, 어떤 삼각형인지, 구분하기
# (Equilateral, Isosceles, Scalence, Invalid)

index = 0

while True:
    Count = 0
    Max_edge = -21e8
    Three_edge = list(map(int, input().split()))
    if Three_edge[0] == 0:
        break

    for i in range(3):
        if Max_edge < Three_edge[i]:
            Max_edge = Three_edge[i]
            index = i

    for j in range(3):
        if index != j:
            Count += Three_edge[j]

    if Max_edge < Count:
        if Three_edge[0] == Three_edge[1]:
            if Three_edge[0] == Three_edge[2]:
                print('Equilateral')
            else:
                print('Isosceles')
        elif Three_edge[1] == Three_edge[2]:
            print('Isosceles')
        elif Three_edge[0] == Three_edge[2]:
            print('Isosceles')
        else:
            print('Scalene')
    else:
        print('Invalid')
