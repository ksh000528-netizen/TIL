# 분수 찾기 (1/1 -> 1/2 -> 2/1 -> 3/1 -> 2/2)

Num = int(input())
Now = 0

for i in range(1, Num):
    if Num - i > 0:
        Num -= i
        Now = i
    else:
        break

if Now == 0:
    print("1/1")
elif Now % 2 == 0:
    Start = [Now, 0]
    if Num == 1:
        print(f"{Start[0]+1}/{Start[1]+1}")
    else:
        for j in range(1, Num):
            Start[0] -= 1
            Start[1] += 1
        print(f"{Start[0]+1}/{Start[1]+1}")

else:
    Start = [0, Now]
    if Num == 1:
        print(f"{Start[0]+1}/{Start[1]+1}")
    else:
        for j in range(1, Num):
            Start[0] += 1
            Start[1] -= 1
        print(f"{Start[0]+1}/{Start[1]+1}")
