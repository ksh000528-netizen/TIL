# 달팽이 문제 (A = 낮에 올라가기, B = 밤에 떨어짐, V = 정상)

Go, Sleep, Top = map(int, input().split())
Count = 0
Morning = 0

if (Top - Go)%(Go -Sleep) > 0:
    Morning = (Top - Go)//(Go - Sleep) + 1
else:
    Morning = (Top - Go) // (Go - Sleep)


print(Morning+1)
