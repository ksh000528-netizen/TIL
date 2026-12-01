# len(), min(), max(), sum() 내장함수를 사용하지 않고 풀이해 봅시다.


########################################################################
# 1번 문제
# Q. 정수 리스트 numbers가 매개변수로 주어질 때,
#    리스트에 저장된 홀수의 개수를 반환하는
#    count_odd() 함수를 완성해 주세요.

def count_odd(numbers):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    cnt = 0
    for i in numbers:
        if i % 2 == 1:
            cnt += 1
    return(cnt)


# 추가 테스트를 위한 코드 작성 가능
# 예) print(count_odd([1, 2, 3]))


############## 테스트 코드 삭제 금지 #################
print(count_odd([4, 7, 2, 9, 11, 6, 8, 3, 10]))  # 4
print(count_odd([1, 5, 7, 12, 14, 16, 19]))       # 4
print(count_odd([2, 4, 6, 8, 10]))                # 0
#####################################################


########################################################################
# 2번 문제
# Q. 정수 리스트 numbers가 매개변수로 주어질 때,
#    리스트에 저장된 짝수의 합을 반환하는
#    sum_even() 함수를 완성해 주세요.
#
# sum() 내장함수를 사용하지 않습니다.

def sum_even(numbers):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    cnt = 0
    for i in numbers:
        if i % 2 == 0:
            cnt += i
    return cnt


# 추가 테스트를 위한 코드 작성 가능
# 예) print(sum_even([1, 2, 3, 4]))


############## 테스트 코드 삭제 금지 #################
print(sum_even([3, 8, 12, 5, 6, 17, 20]))    # 46
print(sum_even([14, 7, 22, 9, 4, 11, 10]))   # 50
print(sum_even([1, 3, 5, 7, 9]))             # 0
#####################################################


########################################################################
# 3번 문제
# Q. 리스트 items가 매개변수로 주어질 때,
#    리스트의 순서를 거꾸로 뒤집은 새로운 리스트를 반환하는
#    reverse_list() 함수를 완성해 주세요.
#
# for문 또는 슬라이싱을 사용합니다.
# reverse()와 reversed()는 사용하지 않습니다.

def reverse_list(items):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    # return (items[::-1])
    cnt = 0
    for i in items:
        cnt += 1
    k = [0] * cnt
    index = 0
    for i in range(cnt-1, -1, -1):
        k[index] = items[i]
        index += 1
    return k

# 추가 테스트를 위한 코드 작성 가능
# 예) print(reverse_list([1, 2, 3]))


############## 테스트 코드 삭제 금지 #################
print(reverse_list([5, 8, 2, 7, 1]))
# [1, 7, 2, 8, 5]

print(reverse_list(['apple', 'banana', 'kiwi']))
# ['kiwi', 'banana', 'apple']

print(reverse_list([10]))
# [10]
#####################################################


########################################################################
# 4번 문제
# Q. 정수 리스트 numbers가 매개변수로 주어질 때,
#    리스트에서 두 번째로 큰 서로 다른 수를 반환하는
#    find_second_largest() 함수를 완성해 주세요.
#
# max(), sort(), sorted()는 사용하지 않습니다.
# 리스트에는 서로 다른 숫자가 두 개 이상 존재한다고 가정합니다.

def find_second_largest(numbers):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    first = -21e8
    second = -21e8
    for i in numbers:
        if first < i:
            first = i
    for i in numbers:
        if first != i and second < i:
            second = i
    return second


# 추가 테스트를 위한 코드 작성 가능
# 예) print(find_second_largest([10, 20, 30]))


############## 테스트 코드 삭제 금지 #################
print(find_second_largest([7, 18, 4, 25, 13, 21]))       # 21
print(find_second_largest([40, 15, 40, 32, 8, 32, 20]))  # 32
print(find_second_largest([-10, -3, -8, -1, -5]))        # -3
#####################################################


########################################################################
# 5번 문제
# Q. 문자열 리스트 words가 매개변수로 주어질 때,
#    각 문자열의 첫 글자를 순서대로 이어 붙인 문자열을 반환하는
#    make_first_letters() 함수를 완성해 주세요.

def make_first_letters(words):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    # ha = []
    # for i in words:
    #     ha += i[0]
    # # ho = "".join(ha)
    # print(ha)
    # ho = ("")
    # for row in ha:
    #     ho += row
    # return ho
    
    ha =""
    for i in words:
       ha += i[0]
    return ha
    

# 추가 테스트를 위한 코드 작성 가능
# 예) print(make_first_letters(['apple', 'banana']))


############## 테스트 코드 삭제 금지 #################
print(make_first_letters(
    ['computer', 'orange', 'desk', 'ice', 'note', 'game']
    # ['computer', 'orange', 'desk', 'ice', 'note', 'game']
))  # coding

print(make_first_letters(
    ['python', 'robot', 'orange', 'gram']
))  # prog

print(make_first_letters(
    ['sun', 'kiwi', 'yellow']
))  # sky
#####################################################


########################################################################
# 6번 문제
# Q. 문자열 리스트 words와 정수 k가 매개변수로 주어질 때,
#    길이가 k 이상인 문자열의 개수를 반환하는
#    count_long_words() 함수를 완성해 주세요.
#
# len() 내장함수를 사용하지 않습니다.

def count_long_words(words, k):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    get = 0
    for i in words:
        cnt = 0
        for j in i:
            cnt += 1
        if cnt >= k:
            get += 1
    return get


words = [
    'ant', 'melon', 'strawberry', 'peach',
    'watermelon', 'grape', 'pineapple', 'pear',
    'blueberry', 'banana', 'mango', 'pomegranate'
]

# 추가 테스트를 위한 코드 작성 가능
# 예) print(count_long_words(words, 3))


############## 테스트 코드 삭제 금지 #################
print(count_long_words(words, 5))   # 10
print(count_long_words(words, 9))   # 5
print(count_long_words(words, 11))  # 1
#####################################################


########################################################################
# 7번 문제
# Q. 이차원 리스트 board가 매개변수로 주어질 때,
#    전체 원소 중 '*'이 아닌 문자의 개수를 반환하는
#    count_non_star() 함수를 완성해 주세요.

def count_non_star(board):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    cnt = 0
    for i in board:
        for j in i:
            if j != '*':
                cnt += 1
    return cnt

# 추가 테스트를 위한 코드 작성 가능
# 예) print(count_non_star([['*', '#']]))


############## 테스트 코드 삭제 금지 #################
print(count_non_star([
    ['*', '@', '*'],
    ['#', '*', '#', '@'],
    ['*', '*', '#']
]))  # 5

print(count_non_star([
    ['*', '*'],
    ['*', '*', '*']
]))  # 0

print(count_non_star([
    ['A', 'B'],
    ['*', 'C'],
    ['D', '*', 'E']
]))  # 5
#####################################################


########################################################################
# 8번 문제
# Q. 이차원 정수 리스트 matrix가 매개변수로 주어집니다.
#    각 행에서 가장 큰 값을 하나씩 찾아 리스트에 저장한 뒤,
#    그 값들의 합계도 함께 구해 주세요.
#
#    각 행의 최댓값들이 저장된 리스트와
#    최댓값들의 총합을 튜플 형태로 반환하는
#    sum_row_max() 함수를 완성해 주세요.
#
#    예를 들어,
#    [[3, 8, 1],
#     [7, 2, 9],
#     [6, 4, 5]]
#
#    라면 각 행의 최댓값은 [8, 9, 6] 이고
#    총합은 23 이므로
#    ([8, 9, 6], 23)
#    을 반환하면 됩니다.
#
#    max()와 sum() 내장함수는 사용하지 않습니다.

def sum_row_max(matrix):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    lst = []
    for i in matrix:
        Max = -21e8
        for j in i:
            if Max < j:
                Max = j
        lst.append(Max)
    cnt = 0
    for i in lst:
        cnt += i
    return lst, cnt
    

# 추가 테스트를 위한 코드 작성 가능
# 예) print(sum_row_max([[1, 2], [3, 4]]))

# sum_row_max([
#     [4, 9, 2],
#     [8, 3, 6],
#     [1, 7, 5]
# ])
############## 테스트 코드 삭제 금지 #################
print(sum_row_max([
    [4, 9, 2],
    [8, 3, 6],
    [1, 7, 5]
]))  # ([9, 8, 7], 24)

print(sum_row_max([
    [12, 5],
    [3, 15]
]))  # ([12, 15], 27)

print(sum_row_max([
    [-7, -2, -9],
    [-4, -8, -1],
    [-6, -3, -5]
]))  # ([-2, -1, -3], -6)
#####################################################


########################################################################
# 9번 문제
# Q. 메뉴별 가격이 저장된 딕셔너리 menu_prices와
#    고객이 주문한 메뉴 리스트 orders가 매개변수로 주어질 때,
#    전체 주문 금액을 반환하는
#    calculate_total() 함수를 완성해 주세요.
#
# sum() 내장함수를 사용하지 않습니다.

def calculate_total(menu_prices, orders):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    pass


# 추가 테스트를 위한 코드 작성 가능
# 예) print(calculate_total({'juice': 3000}, ['juice']))


############## 테스트 코드 삭제 금지 #################
print(calculate_total(
    {'juice': 3500, 'sandwich': 5500, 'cookie': 2000},
    ['juice', 'sandwich', 'cookie']
))  # 11000

print(calculate_total(
    {'ramen': 6500, 'rice': 1500, 'dumpling': 4000},
    ['ramen', 'dumpling', 'dumpling']
))  # 14500

print(calculate_total(
    {'cake': 6000, 'milk': 2500},
    []
))  # 0
#####################################################


########################################################################
# 10번 문제
# Q. 관광지 정보가 저장된 리스트 places_data가 매개변수로 주어집니다.
#    도시명을 key로 하고, 해당 도시에 있는 관광지 이름들을
#    리스트로 묶은 새로운 딕셔너리를 반환하는
#    group_places_by_city() 함수를 완성해 주세요.

def group_places_by_city(places_data):
    # 여기에 코드를 작성하여 함수를 완성합니다.
    pass


# 추가 테스트를 위한 코드 작성 가능
# 예) print(group_places_by_city(places_data))


############## 테스트 코드 삭제 금지 #################
print(group_places_by_city([
    {'place': 'Lotte World Tower', 'city': 'Seoul'},
    {'place': 'Jagalchi Market', 'city': 'Busan'},
    {'place': 'Bukchon Hanok Village', 'city': 'Seoul'},
    {'place': 'Gwangalli Beach', 'city': 'Busan'},
    {'place': 'Hallasan Mountain', 'city': 'Jeju'}
]))
# {
#     'Seoul': ['Lotte World Tower', 'Bukchon Hanok Village'],
#     'Busan': ['Jagalchi Market', 'Gwangalli Beach'],
#     'Jeju': ['Hallasan Mountain']
# }

print(group_places_by_city([
    {'place': 'Expo Science Park', 'city': 'Daejeon'},
    {'place': 'Hanbat Arboretum', 'city': 'Daejeon'},
    {'place': 'Hwaseong Fortress', 'city': 'Suwon'}
]))
# {
#     'Daejeon': ['Expo Science Park', 'Hanbat Arboretum'],
#     'Suwon': ['Hwaseong Fortress']
# }

print(group_places_by_city([
    {'place': 'Nami Island', 'city': 'Gapyeong'}
]))
# {
#     'Gapyeong': ['Nami Island']
# }
#####################################################
########################################################################
# 수고하셨습니다.
