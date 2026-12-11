# 체스판 피스 짝 맞추기 게임 : 킹 1개, 퀸 1개, 룩 2개, 비숍 2개, 나이트 2개, 폰 8개

Perfect_Piece = [1, 1, 2, 2, 2, 8]
Current = list(map(int, input().split()))

for add in range(len(Perfect_Piece)):
    Current[add] = Perfect_Piece[add]-Current[add]

print(*Current)
