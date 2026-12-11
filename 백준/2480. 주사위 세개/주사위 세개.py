# 주사위 문제, 같은 눈 3개 10000 + 눈 * 1000 / 같은 눈 2개 10000 + 눈 * 100 / 제일 큰 눈 * 100

Dice = list(map(int, input().split()))
Count = 0
Max = 0
Equal = 0
flag = 0
for D in range(len(Dice)):
    if flag == 0:
        for I in range(D+1, (len(Dice))):
            if Dice[D] == Dice[I]:
                Count += 1
            if Max <= Dice[I]:
                if Dice[D] <= Dice[I]:
                    Max = Dice[I]
                elif Dice[D] > Dice[I]:
                    Max = Dice[D]
            if Dice[D] == Dice[I]:
                Equal = Dice[I]

            if I == len(Dice) -1:
                if Count > 0:
                    flag = 1
                else:
                    continue



if Count == 2:
    print(10000+(Equal * 1000))
elif Count == 1:
    print(1000+(Equal * 100))
elif Count == 0:
    print(Max * 100)
