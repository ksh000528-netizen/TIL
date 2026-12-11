# 9*9 격자판에 쓰여진 81개 자연수 또는 0이 주어질 때, 이들 중 최댓값을 찾고 그 최댓값이 몇 행 몇 열에
# 위치한 수이닞 구하는 프로그램을 작성하시오.

Map = [list(map(int, input().split())) for _ in range(9)]

Max, Raw, Column = 0, 1, 1

for i in range(len(Map)):
    for j in range(len(Map[i])):
        if Max <= Map[i][j]:
            Max = Map[i][j]
            Raw = i
            Column = j

print(Max)
print(Raw+1, Column+1)
