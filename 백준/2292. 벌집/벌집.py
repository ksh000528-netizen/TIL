# 벌집 문제 중앙의 1번에서 N번방까지 최소 개수의 방을 지나서 갈 때 몇개의 방을 지나가는가 ?

Address = int(input())
Standard = 1
Plus = 6
Count = 1

Now = 1
while Standard < Address:
    Standard += Plus * Now
    Count += 1
    Now += 1

print(Count)
