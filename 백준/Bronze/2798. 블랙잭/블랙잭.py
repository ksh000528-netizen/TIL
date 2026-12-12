
N, M = map(int, input().split())
N_list = list(map(int, input().split()))
Max = -21e8
Sum = 0
path = [-1] * N
def dfs(level, Now):
    global Sum, Max
    if level == 3:
        if Sum <= M:
            if Max <= Sum:
                Max = Sum
                return
            return
        return

    for i in range(Now, N):
        if path[i] == -1:
            path[i] = 0
            Sum += N_list[i]
            dfs(level+1, i+1)
            path[i] = -1
            Sum -= N_list[i]


dfs(0, 0)
print(Max)
