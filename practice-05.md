# Практическая работа № 5. Поиск в глубину и поиск в ширину

### Цель работы

Реализовать DFS и BFS на Python и применить их для обхода графа, поиска компонент связности, проверки двудольности, топологической сортировки и поиска кратчайшего пути.

### Теоретическое введение

Граф удобно задавать списками смежности. Для неориентированного графа каждое ребро записывается у обеих вершин. Для ориентированного графа в списке вершины находятся концы её исходящих дуг. Множество посещённых вершин предотвращает повторный обход и зацикливание на замкнутых маршрутах.

DFS выбирает одного непосещённого соседа и полностью исследует эту ветвь до перехода к следующему соседу. Возврат реализуется через стек или рекурсию. В неориентированном графе запуск из произвольной вершины посещает всю её компоненту. Чтобы перечислить все компоненты, последовательно запускают DFS из каждой ещё не посещённой вершины.

BFS использует очередь FIFO. Начальная вершина имеет расстояние 0. Сначала рассматриваются все её соседи, затем вершины на расстоянии 2 и так далее. В невзвешенном графе первый найденный путь к вершине имеет минимальное число рёбер. Для восстановления пути при первом посещении каждой вершины сохраняют её предшественника.

Двудольность можно проверить, назначая каждой вершине цвет 0 или 1. Новому соседу назначают цвет, противоположный цвету текущей вершины. Если уже окрашенные соседи имеют одинаковый цвет, корректное разбиение невозможно. Для несвязного графа проверка выполняется отдельно в каждой компоненте.

Топологическая сортировка определена для ориентированного ациклического графа. В алгоритме на основе DFS вершину добавляют в список после завершения обхода всех её потомков и затем переворачивают итоговый список. Дуга к вершине, активной в текущем стеке вызовов, означает наличие ориентированного цикла.

При списках смежности оба обхода занимают O(V + E) времени и O(V) дополнительной памяти. DFS удобен для учёта времени завершения обработки вершины. BFS удобен для расчёта расстояний и выделения уровней. Порядок обхода при одинаковом расстоянии и порядок ветвей DFS зависят от порядка соседей.

## Задание 1

### Формулировка задачи

Выполнить DFS и BFS от вершины 1, сравнить порядки посещения. Ожидается 10 посещённых вершин.

Списки смежности: 1: 2, 3; 2: 1, 4, 5; 3: 1, 6, 7; 4: 2, 8; 5: 2, 8; 6: 3, 9; 7: 3, 9; 8: 4, 5, 10; 9: 6, 7, 10; 10: 8, 9.

### Ход решения

Входные данные записываем в словарь смежности. В обоих обходах просматриваем соседей по возрастанию номера.

```python
from collections import deque

def dfs(graph, start, seen, order):
    # Follow each branch before moving to the next neighbour.
    seen.add(start)
    order.append(start)
    for vertex in graph[start]:
        if vertex not in seen:
            dfs(graph, vertex, seen, order)

graph = {
    1:[2,3], 2:[1,4,5], 3:[1,6,7], 4:[2,8], 5:[2,8],
    6:[3,9], 7:[3,9], 8:[4,5,10], 9:[6,7,10], 10:[8,9],
}
order = []
dfs(graph, 1, set(), order)
print('DFS:', *order)
queue, seen, order = deque([1]), {1}, []
# Mark at enqueue time to avoid adding the same vertex twice.
while queue:
    vertex = queue.popleft()
    order.append(vertex)
    for other in graph[vertex]:
        if other not in seen:
            seen.add(other)
            queue.append(other)
print('BFS:', *order)
```

### Результат

```text
DFS: 1 2 4 8 5 10 9 6 3 7
BFS: 1 2 3 4 5 6 7 8 9 10
```

Оба поиска посетили все десять вершин. DFS продвинулся из 1 по ветке через 2, 4 и 8. BFS сначала обработал соседей 2 и 3, а затем перешёл к вершинам следующего уровня.

## Задание 2

### Формулировка задачи

Найти компоненты связности с помощью DFS и проверить каждую компоненту на двудольность с помощью BFS. Для двудольных компонент вывести раскраску.

Неориентированные рёбра: A–B, A–C, B–C, C–D, E–F, F–G, I–J, J–K, K–L, L–I. Вершина H изолирована.

### Ход решения

Используем словарь смежности. DFS собирает компоненты, BFS присваивает цвета и проверяет смежные вершины.

```python
from collections import deque

def components(graph):
    seen = set()
    for start in graph:
        if start in seen:
            continue
        stack, part = [start], []
        seen.add(start)
        while stack:
            vertex = stack.pop()
            part.append(vertex)
            for other in graph[vertex]:
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
        yield sorted(part)

def two_colors(graph, start):
    # Neighbours must be in opposite parts.
    color, queue = {start: 0}, deque([start])
    while queue:
        vertex = queue.popleft()
        for other in graph[vertex]:
            if other not in color:
                color[other] = 1 - color[vertex]
                queue.append(other)
            elif color[other] == color[vertex]:
                return None, (vertex, other)
    return color, None

graph = {
    'A':'BC', 'B':'AC', 'C':'ABD', 'D':'C', 'E':'F', 'F':'EG',
    'G':'F', 'H':'', 'I':'JL', 'J':'IK', 'K':'JL', 'L':'IK',
}
for part in components(graph):
    color, conflict = two_colors(graph, part[0])
    title = '{' + ', '.join(part) + '}'
    if conflict:
        print(title, 'not bipartite, conflict', '-'.join(conflict))
    else:
        print(title, 'bipartite |', ', '.join(f'{v}={color[v]}' for v in part))
```

### Результат

```text
{A, B, C, D} not bipartite, conflict B-C
{E, F, G} bipartite | E=0, F=1, G=0
{H} bipartite | H=0
{I, J, K, L} bipartite | I=0, J=1, K=0, L=1
```

Компонента {A, B, C, D} содержит нечётный цикл A–B–C–A. Путь E–F–G и цикл I–J–K–L–I допускают раскраску в два цвета. Изолированная вершина H образует двудольную компоненту с пустой второй долей.

## Задание 3

### Формулировка задачи

Выполнить топологическую сортировку ориентированного ациклического графа с помощью DFS. Найти кратчайший путь из A в H алгоритмом BFS.

Дуги: A→B, A→C, B→D, B→E, C→E, C→F, D→G, E→G, E→H, F→G, G→H.

### Ход решения

В DFS записываем вершину при выходе из рекурсии. В BFS сохраняем предшественника по первому обнаружению и восстанавливаем путь от H к A.

```python
from collections import deque

graph = {
    'A':'BC', 'B':'DE', 'C':'EF', 'D':'G', 'E':'GH',
    'F':'G', 'G':'H', 'H':'',
}

def topological_order(graph):
    state, order = {}, []

    def visit(vertex):
        if state.get(vertex) == 1:
            raise ValueError('Directed cycle')
        if state.get(vertex) == 2:
            return
        state[vertex] = 1
        for other in graph[vertex]:
            visit(other)
        state[vertex] = 2
        order.append(vertex)  # Record only after all outgoing edges.

    for vertex in graph:
        visit(vertex)
    return order[::-1]

def shortest_path(graph, start, finish):
    prev, queue = {start: None}, deque([start])
    while queue:
        vertex = queue.popleft()
        if vertex == finish:
            path = []
            while vertex is not None:
                path.append(vertex)
                vertex = prev[vertex]
            return path[::-1]
        for other in graph[vertex]:
            if other not in prev:
                prev[other] = vertex  # First discovery gives shortest distance.
                queue.append(other)
    return []

print('Topological order:', *topological_order(graph))
path = shortest_path(graph, 'A', 'H')
print('Shortest path:', ' -> '.join(path))
print('Length:', len(path) - 1)
```

### Результат

```text
Topological order: A C F B E D G H
Shortest path: A -> B -> E -> H
Length: 3
```

Начало каждой дуги расположено в топологическом порядке раньше её конца. От A до H требуется три дуги. Есть два кратчайших пути через E, а программа выбирает путь через B, поскольку B обрабатывается раньше C.

### Выводы по работе

Реализованы обходы DFS и BFS. На примерах проверены выделение компонент, поиск конфликта двудольной раскраски, топологическая сортировка и восстановление кратчайшего пути. При проверке важно соблюдать направление дуг и фиксировать порядок просмотра соседей.

### Контрольные вопросы

1. DFS сначала углубляется по ветви. BFS идёт по уровням расстояния.

2. В DFS используется стек. В BFS используется очередь FIFO.

3. Время при списках смежности — O(V + E), дополнительная память — O(V).

4. BFS проходит уровни по возрастанию длины пути. DFS может сначала обойти более длинную ветвь.

5. Каждый запуск DFS из ещё не посещённой вершины выделяет одну компоненту неориентированного графа.

6. Раскрашиваем соседей в противоположные цвета и проверяем конфликт во всех компонентах.

7. Это линейный порядок, в котором каждая дуга направлена от более ранней вершины к более поздней. Он существует для DAG.

8. При наличии цикла корректного порядка нет. DFS с тремя состояниями обнаруживает дугу к активной вершине.

9. От цели последовательно идём к её предшественникам до старта, затем разворачиваем список.

10. DFS удобен для компонент и топологической сортировки. BFS удобен для кратчайших путей в невзвешенном графе и уровней.
