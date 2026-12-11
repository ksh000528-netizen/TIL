# 크로아티아 알파벳 변경법 개수 세기

Croatia = ["c=", "c-", "dz=", "d-", "lj", "nj", "s=", "z="]
Count = 0

Check = input()
Word = [0] * len(Check)

for i in range(len(Check)):
    if i + 1 < len(Check):
        if Check[i] + Check[i+1] in Croatia:
            Word[i] = Check[i] + Check[i+1]
            Count += 1
        elif i + 2 < len(Check):
            if Check[i] + Check[i+1] + Check[i+2] in Croatia:
                Word[i] = Check[i] + Check[i+1] + Check[i+2]
                Count += 1
            else:
                Count += 1
        else:
            Count += 1
    else:
        Count += 1

for i in range(len(Word)):
    if Word[i] != 0:
        Count -= 1

print(Count)
