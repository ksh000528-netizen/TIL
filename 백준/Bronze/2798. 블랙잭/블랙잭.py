
N, M = map(int, input().split())
N_list = list(map(int, input().split()))
Max = -21e8
Sum = 0
def dfs(level, Now):
    global Sum, Max
    if level == 3:
        if Sum <= M:
            if Max <= Sum:
                Max = Sum
                return
            else:
                return
        else:
            return

    for i in range(Now, N):
            Sum += N_list[i]
            dfs(level+1, i+1)
            Sum -= N_list[i]


dfs(0, 0)
print(Max)
