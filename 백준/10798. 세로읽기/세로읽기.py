# 5줄의 단어가 주어 졌을 때,세로 순서대로 한개씩 출력하기

BlackBoard = [""] * 5

for i in range(5):
    BlackBoard[i] = list(map(str, input()))
count = 0
index = 0
for i in range(5):
    count += len(BlackBoard[i])

for _ in range(count):
    for i in range(5):
        if index <= len(BlackBoard[i]):
            for j in range(len(BlackBoard[i])):
                if j == index:
                    print(BlackBoard[i][j], end = "")
                    break
    index += 1
